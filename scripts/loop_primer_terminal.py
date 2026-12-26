#!/usr/bin/env python3
"""Configure and monitor an explicitly authorized article-loop attempt in a TTY."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import curses
from dataclasses import dataclass, field as dataclass_field
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
import textwrap
import time

if __package__:
    from . import local_loopback_full_cycle as runner
    from . import loop_primer_visualizer as visualizer
else:
    import local_loopback_full_cycle as runner
    import loop_primer_visualizer as visualizer
from article_loop.gateway_evidence import luna_model_group
from article_loop.inference import credential_usable
from article_loop.inference_backends import list_luna_models, luna_catalog_status
from article_loop.ingestion import IngestionError
from article_loop.latex_source import MAX_TEX_BYTES, TEX_INPUT, checked_text
from article_loop.omniroute_catalog import resolve_selection, substitute, without_refused


PRODUCERS = (*runner.WORKER_ROLES, *runner.EXTENSION_ROLES)
ROLE_IDS = (*PRODUCERS, *runner.AMKL_REVIEW_ROLES)
ROLE_GROUPS = {
    **{f"W1{i}": "S10 Estrut." for i in (1, 2, 3)},
    **{f"W2{i}": "S20 Verif.M" for i in (1, 2, 3)},
    **{f"W3{i}": "S30 Fortal." for i in (1, 2, 3)},
    **{f"W4{i}": "S40 Textual" for i in (1, 2, 3)},
    **{f"W5{i}": "S50 Format." for i in (1, 2, 3)},
    **{f"W6{i}": "S60 Relac." for i in (1, 2, 3)},
    **{f"W7{i}": "S70 Análise" for i in (1, 2, 3)},
    "juror-math": "Júri Cego",
    "juror-contrib": "Júri Cego",
    "juror-clarity": "Júri Cego",
    "meta-reviewer": "Meta-Rev.",
}
# Offline list, used only while the gateway cannot be read (ADR-128).
CATALOG = Path("docs/examples/omniroute-terminal-models.json")
SIDES = (PRODUCERS, runner.AMKL_REVIEW_ROLES)
PRESET = Path("runtime/loop-primer-preset.json")
API_KEY_ENV = "OMNIROUTE_API_KEY"
_DOTENV_KEY = re.compile(r"^\s*(?:export[ \t]+)?OMNIROUTE_API_KEY[ \t]*=(.*)$")
STOP_LABELS = {
    "max_started_cycles": "limite de ciclos iniciados",
    "max_completed_cycles": "limite total de ciclos",
    "max_cycles_without_champion": "limite de ciclos sem champion",
    "document_saturated": "texto saturado e expansões esgotadas",
}


class TerminalError(RuntimeError):
    pass


class Cancelled(TerminalError):
    """Esc: the wizard goes back one page, or leaves when there is none."""


class DocumentError(TerminalError):
    """The chosen source cannot be used; the menu suggests another one."""


def draw(screen, title, lines, footer="", *, highlight=None):
    screen.erase()
    height, width = screen.getmaxyx()
    if height < 5 or width < 3:
        return
    screen.addnstr(0, 0, "LOOP-PRIMER", width - 1, curses.A_BOLD)
    screen.addnstr(2, 0, title, width - 1, curses.A_BOLD)
    for row, line in enumerate(lines[:height - 5], start=3):
        screen.addnstr(row, 0, line, width - 1, curses.A_REVERSE if row - 3 == highlight else curses.A_NORMAL)
    screen.addnstr(height - 1, 0, footer, width - 1, curses.A_DIM)
    screen.refresh()


def field(screen, title, label, *, lines=(), secret=False, hint="", initial="", scroll_lines=False):
    buffer = list(initial)
    cursor = len(buffer)
    line_offset = 0
    while True:
        width = screen.getmaxyx()[1]
        value = "*" * len(buffer) if secret else "".join(buffer)
        if len(value) > max(1, width - 5):
            offset = max(0, cursor - max(1, width - 5))
            value = value[offset:]
        draw(screen, title, [label, "> " + value, *lines[line_offset:]], hint or "Enter confirma · Esc volta")
        key = screen.get_wch()
        if key in ("\n", "\r", curses.KEY_ENTER):
            return "".join(buffer)
        if key == "\x1b":
            raise Cancelled()
        if key == "\x15":
            buffer.clear()
            cursor = 0
        elif key in (curses.KEY_BACKSPACE, "\x7f", "\b") and cursor:
            cursor -= 1
            del buffer[cursor]
        elif key == curses.KEY_DC and cursor < len(buffer):
            del buffer[cursor]
        elif key == curses.KEY_LEFT:
            cursor = max(0, cursor - 1)
        elif key == curses.KEY_RIGHT:
            cursor = min(len(buffer), cursor + 1)
        elif key == curses.KEY_HOME:
            cursor = 0
        elif key == curses.KEY_END:
            cursor = len(buffer)
        elif scroll_lines and key in (curses.KEY_PPAGE, curses.KEY_NPAGE):
            page = max(1, screen.getmaxyx()[0] - 7)
            movement = page if key == curses.KEY_NPAGE else -page
            line_offset = min(max(0, len(lines) - page), max(0, line_offset + movement))
        elif isinstance(key, str) and key.isprintable() and len(buffer) < 4096:
            buffer.insert(cursor, key)
            cursor += 1


def notice(screen, title, lines):
    draw(screen, title, lines, "Pressione Enter para continuar")
    while screen.get_wch() not in ("\n", "\r", curses.KEY_ENTER):
        pass


def choose(screen, title, lines, options, selected=0):
    """Menu at the end of a run. Esc only highlights the last option, so no single key leaves the CLI."""
    while True:
        height, width = screen.getmaxyx()
        visible = min(len(options), max(1, height - 5))
        offset = max(0, selected - visible + 1)
        wrapped = [part for line in lines for part in textwrap.wrap(line, max(1, width - 2), break_on_hyphens=False) or [""]]
        summary = [*wrapped[:max(0, height - 6 - visible)], ""] if height - 6 >= visible else []
        rows = [f"{'>' if index == selected else ' '} {index + 1}. {options[index]}"
                for index in range(offset, offset + visible)]
        draw(screen, title, [*summary, *rows], "↑↓ ou número escolhe  ·  Enter confirma",
             highlight=len(summary) + selected - offset)
        key = screen.get_wch()
        if key in ("\n", "\r", curses.KEY_ENTER):
            return selected
        if key == "\x1b":
            selected = len(options) - 1
        elif key in (curses.KEY_UP, curses.KEY_DOWN):
            selected = (selected + (1 if key == curses.KEY_DOWN else -1)) % len(options)
        elif isinstance(key, str) and key in "123456789"[:len(options)]:
            selected = int(key) - 1


def _read_private_input(path: Path, maximum: int) -> str:
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o022 or info.st_size > maximum):
            raise ValueError("expected a bounded local configuration file")
        data = stream.read(maximum + 1)
    if len(data) > maximum:
        raise ValueError("local configuration exceeds its file limit")
    return data.decode("utf-8")


def configured_key():
    inherited = os.environ.get(API_KEY_ENV)
    if credential_usable(inherited):
        return inherited
    key = None
    try:
        text = _read_private_input(runner.ROOT / ".env", 65_536)
        for line in text.splitlines():
            if assignment := _DOTENV_KEY.fullmatch(line):
                parts = shlex.split(assignment[1], comments=True)
                key = parts[0] if len(parts) == 1 and credential_usable(parts[0]) else None
    except (OSError, ValueError):
        return None
    return key


def ask_key(screen, existing=None, *, hint=""):
    label = ("Chave de API configurada. Enter mantém a atual ou digite outra"
             if existing else "Chave de API do OmniRoute")
    while True:
        value = field(screen, "01  OmniRoute", label, secret=True, hint=hint)
        if value == "" and existing:
            return existing
        if credential_usable(value):
            return value
        notice(screen, "01  OmniRoute", ["Digite uma chave válida, sem espaços."])


def with_extension_models(models):
    """A selection made before ADR-138 names 19 roles; the six new ones follow their closest role."""
    return {**{role: models[other] for role, other in runner.EXTENSION_MODEL_FALLBACK.items()}, **models}


def load_preset(root):
    try:
        path = runner._contained(root, PRESET)
        preset = json.loads(_read_private_input(path, 4096))
        if (not isinstance(preset, dict) or set(preset) != {"models", "cycle_policy"}
                or not isinstance(preset["models"], dict)
                or not set(ROLE_IDS) - set(runner.EXTENSION_ROLES) <= set(preset["models"]) <= set(ROLE_IDS)):
            raise ValueError("invalid preset")
        for model in preset["models"].values():
            luna_model_group(model)
        return with_extension_models(preset["models"]), runner.CyclePolicy.from_document(preset["cycle_policy"])
    except (OSError, ValueError, runner.LocalCycleError):
        return {}, runner.CyclePolicy()


def save_preset(root, choices, total, without):
    path = runner._contained(root, PRESET)
    path.parent.mkdir(mode=0o700, exist_ok=True)
    preset = {"models": choices, "cycle_policy": {"max_completed_cycles": total,
                                                  "max_cycles_without_champion": without}}
    runner._atomic_config(path, runner._canonical(preset) + b"\n")


def load_catalog(screen, root, key):
    """Read the models OmniRoute offers now; returns the key too, which the gateway may refuse."""
    while True:
        draw(screen, "02  Modelos", ["Consultando os modelos disponíveis no OmniRoute."])
        report = list_luna_models(key)
        status = luna_catalog_status(report)
        if status == "listed" and report["models"]:
            return report["models"], report["aliases"], True, key
        if status != "credential_rejected":
            break
        notice(screen, "Chave recusada pelo OmniRoute", ["Informe outra chave."])
        key = ask_key(screen)
    models = json.loads((root / CATALOG).read_bytes())
    notice(screen, "02  Modelos", [f"O catálogo do OmniRoute não respondeu ({status}).",
                                   f"Usando a lista offline de {len(models)} modelos, que pode estar desatualizada."])
    return models, {}, False, key


def maintenance_arguments(models):
    default = runner.maintenance_harness.MODEL
    model = default if default in models else substitute(default, models)
    if model is None:
        return []
    return ["--maintenance"] if model == default else ["--maintenance", "--maintenance-model", model]


def extension_arguments(options):
    """ADR-138: both extensions are on unless the command line turns them off."""
    arguments = [] if getattr(options, "no_dynamic_tasks", False) else ["--dynamic-tasks"]
    if not getattr(options, "no_related_research", False):
        arguments.append("--related-research")
        for name in ("saturation_cycles", "max_expansions"):
            if value := getattr(options, name, None):
                arguments += ["--" + name.replace("_", "-"), str(value)]
    return arguments


def filter_models(models, query):
    needle = query.strip().casefold()
    if not needle:
        return list(models)
    tokens = needle.split()
    return [model for model in models if all(token in model.casefold() for token in tokens)]


def scrollbar(total, visible, offset):
    """One character per visible row; blank when everything fits."""
    if total <= visible:
        return [" "] * visible
    thumb = max(1, visible * visible // total)
    top = round(offset * (visible - thumb) / (total - visible))
    return ["█" if top <= row < top + thumb else "│" for row in range(visible)]


def with_scrollbar(rows, bar, width):
    room = max(1, width - 3)
    return [f"{row[:room]:<{room}} {mark}" for row, mark in zip(rows, bar)]


@contextmanager
def mouse_events():
    """Wheel and click while a list is open; the terminal keeps its own text selection elsewhere."""
    try:
        wheel = curses.BUTTON4_PRESSED | getattr(curses, "BUTTON5_PRESSED", 0)
        _, previous = curses.mousemask(curses.BUTTON1_PRESSED | wheel)
        curses.mouseinterval(0)
    except curses.error:
        yield
        return
    try:
        yield
    finally:
        curses.mousemask(previous)


def choose_model_from_catalog(screen, role, models, current, *, rejected=()):
    """Search field over a scrollable list; returns None when closed without a choice."""
    query = ""
    home = models.index(current) if current in models else 0
    cursor, offset = home, max(0, home - screen.getmaxyx()[0] // 3)  # The current model opens mid-list.
    with mouse_events():
        while True:
            filtered = filter_models(models, query)
            last = max(0, len(filtered) - 1)
            cursor = min(max(0, cursor), last)
            height, width = screen.getmaxyx()
            header = [f"Buscar: {query}_" + ("" if query else "   parte do nome ou do provedor, ex.: opus high"),
                      f"{len(filtered)} de {len(models)} modelos"]
            visible = max(1, height - 5 - len(header))
            title = f"02  Escolher modelo · {role} ({ROLE_GROUPS.get(role, '')})"
            if height < 9:
                draw(screen, title, ["Aumente a altura do terminal."])
            else:
                offset = max(0, min(max(offset, cursor - visible + 1), cursor, len(filtered) - visible))
                shown = filtered[offset:offset + visible]
                rows = [f"{'>' if model == filtered[cursor] else ' '} {model}"
                        + ("  [atual]" if model == current else "")
                        + ("  [recusado]" if model in rejected else "") for model in shown]
                rows = with_scrollbar(rows, scrollbar(len(filtered), visible, offset), width)
                draw(screen, title, [*header, *(rows or ["  Nenhum modelo encontrado. Ctrl+U limpa a busca."])],
                     "Enter escolhe · Esc volta · ↑↓ PgUp/PgDn ou mouse rolam · Ctrl+U limpa",
                     highlight=len(header) + cursor - offset if rows else None)
            key = screen.get_wch()
            if key == "\x1b":
                return None
            if key in ("\n", "\r", curses.KEY_ENTER):
                if filtered:
                    return filtered[cursor]
            elif key == "\x15" or key in (curses.KEY_BACKSPACE, "\x7f", "\b"):
                query = "" if key == "\x15" else query[:-1]
                cursor = 0 if query else home
            elif key in (curses.KEY_UP, curses.KEY_DOWN):
                cursor = (cursor + (1 if key == curses.KEY_DOWN else -1)) % (last + 1)
            elif key in (curses.KEY_PPAGE, curses.KEY_NPAGE):
                cursor += visible if key == curses.KEY_NPAGE else -visible
            elif key in (curses.KEY_HOME, curses.KEY_END):
                cursor = 0 if key == curses.KEY_HOME else last
            elif key == curses.KEY_MOUSE:
                try:
                    _, column, line, _, state = curses.getmouse()
                except curses.error:
                    continue
                row = line - 3 - len(header)
                if state & curses.BUTTON4_PRESSED:
                    cursor -= 3
                elif state & getattr(curses, "BUTTON5_PRESSED", 0):
                    cursor += 3
                elif state & curses.BUTTON1_PRESSED and 0 <= row < visible:
                    cursor = (row * last // max(1, visible - 1) if column >= width - 3 and len(filtered) > visible
                              else offset + row)
            elif isinstance(key, str) and key.isprintable() and len(query) < 64:
                query += key
                cursor = 0


def pick_models(screen, models, choices, *, aliases=None, live=False, rejected=(), replaced=None):
    replaced = {} if replaced is None else replaced
    active = next((i for i, role in enumerate(ROLE_IDS) if choices[role] in rejected), 0)
    problem = ""
    while True:
        if screen.getmaxyx()[0] < 9:
            draw(screen, "02  Modelos por papel", ["Aumente a altura do terminal."])
        else:
            visible = screen.getmaxyx()[0] - 7
            offset = min(max(0, active - visible + 1), max(0, len(ROLE_IDS) - visible))
            rows = [f"{'>' if i == active else ' '} {role:<14} [{ROLE_GROUPS.get(role, ''):<11}]  {choices[role]}"
                    + ("  [recusado]" if choices[role] in rejected
                       else f"  [trocado: era {replaced[role]}]" if role in replaced else "")
                    for i, role in enumerate(ROLE_IDS) if offset <= i < offset + visible]
            rows = with_scrollbar(rows, scrollbar(len(ROLE_IDS), visible, offset), screen.getmaxyx()[1])
            draw(screen, "02  Modelos por papel",
                 [f"Papel {active + 1}/{len(ROLE_IDS)}  ·  {len(models)} modelos {'disponíveis agora' if live else 'na lista offline'}",
                  *rows, problem or (f"{ROLE_IDS[active]} usava {replaced[ROLE_IDS[active]]}"
                                     if ROLE_IDS[active] in replaced else "")],
                 "Enter avança · Espaço busca modelo · P workers · A avaliação · M ID · Esc volta",
                 highlight=1 + active - offset)
        key = screen.get_wch()
        if key == "\x1b":
            raise Cancelled()
        role = ROLE_IDS[active]
        if key in (curses.KEY_UP, curses.KEY_DOWN):
            active = (active + (1 if key == curses.KEY_DOWN else -1)) % len(ROLE_IDS)
        elif key in (" ", "/", "l", "L", curses.KEY_LEFT, curses.KEY_RIGHT):
            chosen = choose_model_from_catalog(screen, role, models, choices[role], rejected=rejected)
            if chosen is not None:
                choices[role] = chosen
                replaced.pop(role, None)
                problem = ""
        elif key in ("m", "M"):
            try:
                custom = field(screen, "02  Modelo personalizado",
                               f"Informe <provedor>/<modelo> para {role}", initial=choices[role]).strip()
            except Cancelled:
                continue
            custom = (aliases or {}).get(custom, custom)
            try:
                luna_model_group(custom)
            except ValueError as error:
                problem = str(error)
            else:
                if live and custom not in models:
                    problem = f"O OmniRoute não oferece {custom} agora."
                    continue
                if custom not in models:
                    models.append(custom)
                choices[role] = custom
                replaced.pop(role, None)
                problem = ""
        elif key in ("p", "P", "a", "A"):
            group = PRODUCERS if key.lower() == "p" else runner.AMKL_REVIEW_ROLES
            choices.update(dict.fromkeys(group, choices[role]))
            for item in group:
                replaced.pop(item, None)
        elif key in ("\n", "\r", curses.KEY_ENTER):
            production = {luna_model_group(choices[item]) for item in PRODUCERS}
            review = {luna_model_group(choices[item]) for item in runner.AMKL_REVIEW_ROLES}
            if any(model in rejected for model in choices.values()):
                problem = "Troque os modelos marcados como recusados."
            elif not production & review:
                return choices
            else:
                problem = "Escolha modelos distintos para produção e avaliação."


def selected_file(value):
    if not value:
        return None
    try:
        path = Path(os.path.abspath(Path(value).expanduser()))
        if path.resolve(strict=True) == path and path.is_file():
            return path
    except (OSError, RuntimeError, ValueError):
        pass
    raise TerminalError("Selecione um arquivo regular sem links simbólicos.")


def file_dialog():
    """Path of the desktop chooser, or None when there is no graphical session (ADR-129)."""
    if not (os.environ.get("WAYLAND_DISPLAY") or os.environ.get("DISPLAY")):
        return None
    return shutil.which("zenity")


def browse_file(screen, title, label, suffix, folder):
    """Open the file manager window; returns the chosen path, "" if closed, None if it failed."""
    command = [file_dialog(), "--file-selection", f"--title=LOOP-PRIMER · {label}", f"--filename={folder}{os.sep}",
               f"--file-filter=Arquivos {suffix} | *{suffix} *{suffix.upper()}", "--file-filter=Todos os arquivos | *"]
    environment = {name: value for name, value in os.environ.items() if name != API_KEY_ENV}
    draw(screen, title, [label, "", "Escolha o arquivo na janela que foi aberta."], "Esc fecha a janela")
    try:
        child = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL, env=environment)
    except OSError:
        return None
    closed = False
    screen.timeout(150)
    try:
        while child.poll() is None and not closed:
            try:
                closed = screen.get_wch() == "\x1b"
            except curses.error:
                pass  # No key within the interval.
    finally:
        screen.timeout(-1)
        if child.poll() is None:
            child.terminate()
        output, _ = child.communicate()
    if closed or child.returncode == 1:
        return ""
    return os.fsdecode(output).removesuffix("\n") or None if child.returncode == 0 else None


def ask_path(screen, title, label, suffix, *, folder=None, strict=False, current=None, change=False):
    """Choose a file in the desktop window, or type its path when that is not possible.

    A file chosen before is kept with Enter, so going back never forces another choice.
    With change, the window opens at once.
    """
    folder = folder or next((path for path in (runner.ROOT / "manuscritos", Path.home()) if path.is_dir()), Path("/"))
    if current is not None:
        folder = current.parent
    windowed = file_dialog() is not None
    typing = not windowed
    problem = ""
    asking = windowed and current is not None and not change
    while True:
        if asking:
            keep = [f"Arquivo atual: {current}", ""] if current is not None else [""]
            draw(screen, title, [label, *keep, problem],
                 "Enter mantém  ·  J escolhe outro  ·  D digita o caminho  ·  Esc volta" if current is not None
                 else "Enter abre a janela  ·  D digita o caminho  ·  Esc volta")
            key = None
            while key not in ("\n", "\r", curses.KEY_ENTER, "j", "J", "d", "D", "\x1b"):
                key = screen.get_wch()
            if key == "\x1b":
                raise Cancelled()
            if current is not None and key in ("\n", "\r", curses.KEY_ENTER):
                value = str(current)
            else:
                asking, typing, problem = False, key in ("d", "D"), ""
                continue
        elif typing:
            try:
                value = field(screen, title, f"Caminho: {label}", lines=[problem] if problem else (),
                              initial=str(current) if current is not None else "")
            except Cancelled:
                if not windowed:
                    raise
                asking, typing, problem = True, False, ""
                continue
        else:
            value = browse_file(screen, title, label, suffix, folder)
            if value is None:
                windowed, typing = False, True
                problem = "A janela de arquivos não abriu. Digite o caminho."
                continue
        if value:
            try:
                path = selected_file(value)
                if strict and path.suffix.lower() != suffix:
                    raise TerminalError(f"Selecione um arquivo {suffix}.")
                return path
            except TerminalError as error:
                problem = str(error)
        else:
            problem = "Informe o caminho do arquivo." if typing else "Nenhum arquivo selecionado."
        asking = not typing


def stage_file(source, destination, maximum):
    source = selected_file(str(source))
    with os.fdopen(os.open(source, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= maximum:
            raise TerminalError(f"Arquivo vazio ou fora do limite de tamanho: {source.name}")
        data = stream.read(maximum + 1)
        end = os.fstat(stream.fileno())
        if (len(data) != info.st_size or end.st_mtime_ns != info.st_mtime_ns
                or end.st_ctime_ns != info.st_ctime_ns):
            raise TerminalError(f"O arquivo mudou durante a cópia: {source.name}")
    destination.write_bytes(data)


def stage_latex(directory, latex):
    if latex.suffix.lower() != ".tex":
        raise TerminalError("Selecione um arquivo .tex.")
    staged = directory / TEX_INPUT.name
    stage_file(latex, staged, MAX_TEX_BYTES)
    checked_text(staged.read_bytes())


def ask_limit(screen, label, *, total=False, previous=None):
    hint = ("Em branco: sem teto · Ctrl+U limpa · Enter confirma · Esc volta"
            if total else "Em branco: sem limite · Ctrl+U limpa · Enter confirma · Esc volta")
    while True:
        raw = field(screen, "04  Configuração do ciclo", label, hint=hint,
                    initial=str(previous) if previous is not None else "")
        if raw == "":
            return None
        try:
            return runner._positive_cycle_count(raw)
        except argparse.ArgumentTypeError:
            notice(screen, "04  Configuração do ciclo", ["Use um número inteiro positivo ou deixe em branco."])


def child_command(arguments, key):
    interpreter = sys.executable
    command = [interpreter, str(runner.ROOT / "scripts/amkl_gateway_isolation.py"), "--",
               interpreter, str(runner.ROOT / "scripts/local_loopback_full_cycle.py"), *arguments]
    return subprocess.Popen(command, cwd=runner.ROOT, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            env={**os.environ, API_KEY_ENV: key})


def show_progress(attempt, elapsed):
    try:
        progress = runner.cycle_status(attempt)
    except (OSError, ValueError, runner.LocalCycleError):
        return ["Aguardando leitura do progresso da tentativa.", f"Tempo de sessão  {elapsed}s"]
    completed = progress.get("completed_cycles", 0)
    lines = [f"Ciclos completos     {completed}",
             f"Sem champion         {progress.get('cycles_without_champion', 0)} consecutivos",
             f"Champions promovidos {progress.get('champion_promotions', 0)}",
             f"Tempo de sessão      {elapsed}s"]
    rejected = progress.get("rejected_cycles", 0)
    if rejected:
        lines.insert(1, f"Ciclos rejeitados    {rejected}")
    reasons = progress.get("stop_reasons", [])
    if reasons:
        lines.append("Parada  " + " e ".join(STOP_LABELS.get(item, item) for item in reasons))
    else:
        attempt_root = runner._attempt_dir(attempt)
        incident = attempt_root / "state/maintenance/incident.json"
        lines.append("Agente de manutenção avaliando a parada" if incident.is_file()
                     else f"Acompanhando ciclo {completed + rejected + 1}")
    return lines


def reply_to_return(screen, attempt, request, api_key):
    width = max(1, screen.getmaxyx()[1] - 2)
    lines = []
    for label, name in (("Motivo", "reason"), ("Pedido", "question")):
        safe = "".join(char if char.isprintable() else " " for char in request[name])
        sanitized = " ".join(safe.replace(api_key, "[oculto]").split())
        lines.extend(textwrap.wrap(f"{label} — {sanitized}", width))
    try:
        answer = field(screen, "06  Entrada devolvida",
                       f"{request['from_role']} aguarda esclarecimento",
                       lines=lines, scroll_lines=True, hint="Enter envia · PgUp/PgDn rola · Esc dispensa").strip()
    except Cancelled:
        answer = None
    if answer != "":
        runner.reply_to_input(attempt, request["id"], answer)


def run_child(screen, title, arguments, key, *, attempt=None):
    attrs = visualizer.init_curses_colors() if attempt else None
    live_state = None
    last_poll = 0.0
    tick = 0
    with child_command(arguments, key) as child, ThreadPoolExecutor(max_workers=1) as readers:
        pending = readers.submit(child.communicate)
        started = time.monotonic()
        while not pending.done():
            now = time.monotonic()
            elapsed = int(now - started)
            try:
                if attempt and (returns := runner.pending_inputs(attempt)):
                    try:
                        reply_to_return(screen, attempt, returns[0], key)
                    except runner.LocalCycleError as error:
                        if not pending.done():
                            notice(screen, title, [str(error)])
                    last_poll = 0.0
                    continue
                if attempt:
                    if live_state is None or (now - last_poll) >= 0.45:
                        live_state = visualizer.collect_live_state(
                            attempt, elapsed_seconds=elapsed, previous=live_state,
                        )
                        last_poll = now
                    else:
                        live_state.elapsed_seconds = elapsed
                    visualizer.draw_curses(screen, live_state, tick, attrs=attrs,
                                           footer="Esquema animado ao vivo (persistente ciclo a ciclo) · Ctrl+C solicita interrupção")
                    tick += 1
                    time.sleep(0.15)
                else:
                    spin = visualizer.SPINNER[tick % len(visualizer.SPINNER)]
                    draw(screen, title, [f"{spin} Verificando entradas e congelando o plano.", f"Tempo  {elapsed}s"],
                         "Ctrl+C solicita interrupção")
                    tick += 1
                    time.sleep(0.2)
            except KeyboardInterrupt:
                # The foreground process group also receives SIGINT. Wait for
                # the runner to publish its outcome before restoring the TTY.
                draw(screen, title, ["Aguardando registro da interrupção."])
        stdout, _ = pending.result()
    if attempt:
        final_elapsed = int(time.monotonic() - started)
        final_state = visualizer.collect_live_state(attempt, elapsed_seconds=final_elapsed, previous=live_state)
        visualizer.draw_curses(screen, final_state, tick, attrs=attrs,
                               footer="Execução finalizada · carregando relatório...")
    try:
        result = json.loads(stdout)
    except (ValueError, UnicodeError) as error:
        raise TerminalError("O runner terminou sem relatório. Confira o isolamento local e o status da tentativa.") from error
    if not isinstance(result, dict):
        raise TerminalError("O runner retornou um relatório inválido.")
    return child.returncode, result


def report_status(result, key):
    value = result.get("cause") or result.get("status", "indisponível")
    return " ".join(str(value).replace(key, "[oculto]").split())[:512]


def prepare_and_run(screen, arguments, key, total, without):
    code, plan = run_child(screen, "05  Preparação", arguments, key)
    if code != 0:
        return code, plan, None
    attempt, digest = plan["attempt_id"], plan["plan_sha256"]
    frozen = plan["limits"]
    summary = [f"Ciclos completos  {total if total is not None else 'sem teto'}",
               f"Sem champion    {without if without is not None else 'sem limite'}"]
    if frozen["max_calls"] is None:
        summary.append("Inferência      Dimensionada pelo contexto")
    else:
        summary.extend([f"Teto técnico    {frozen['max_calls']} chamadas · {frozen['max_tokens']} tokens",
                        f"Prazo técnico   {frozen['max_wall_seconds']} segundos"])
    summary.append(f"Tentativa       {attempt}")
    departments = plan.get("execution", {}).get("departments", {})
    if "S70" in departments:
        summary.append("Tarefas         S70 analisa cada texto novo e os agentes podem pedir trabalho uns aos outros")
    if "S60" in departments:
        summary += ["Expansão        Com o texto saturado, S60 pesquisa assuntos relacionados",
                    "                e envia consultas curtas a buscadores externos pelo OmniRoute"]
    if runner.maintenance_harness.authorized(plan):
        summary.append(f"Em caso de bloqueio, uma consulta a {plan['maintenance']['model']} pode usar 5 min de eventos.")
    for index, model in enumerate(sorted(set(plan.get("models", {}).values()))):
        summary.append(f"{'Modelos' if index == 0 else '':<15} {model}")
    if plan.get("maintenance_handoff"):
        summary.append(f"Devolução       {plan['maintenance_handoff']['role']} vai reapresentar a tarefa original")
    if source_copies := plan.get("source_copies"):
        for role, label in (("original", "Original congelado"), ("context", "Contexto dos workers"),
                            ("editable", "Base para edição")):
            if role in source_copies:
                summary.extend((label, source_copies[role]["sha256"]))
    label = "Digite INICIAR para autorizar as chamadas ao OmniRoute"
    prompt = label
    try:
        while field(screen, "05  Autorizar execução", prompt, lines=summary, scroll_lines=True,
                    hint="Enter confirma · PgUp/PgDn revê o plano · Esc volta") != "INICIAR":
            prompt = f"Nada foi iniciado. {label}"
    except Cancelled:
        raise Cancelled(f"Tentativa preparada: {attempt}") from None
    try:
        code, outcome = run_child(screen, "06  Execução", ["run", "--attempt-id", attempt, "--plan-sha256", digest],
                                  key, attempt=attempt)
    except TerminalError as error:
        raise TerminalError(f"{error} Tentativa: {attempt}") from error
    return code, outcome, attempt


@dataclass
class Session:
    """What the pages collected; going back keeps every value."""
    options: argparse.Namespace
    root: Path
    choices: dict
    total: int | None
    without: int | None
    maintenance_from: str | None
    amkl: Path | None = None
    math: Path | None = None
    key: str | None = None
    latex: Path | None = None
    models: list | None = None  # None: read the catalog again before using it.
    aliases: dict = dataclass_field(default_factory=dict)
    live: bool = False
    replaced: dict = dataclass_field(default_factory=dict)
    lost: tuple = ()
    refused: set = dataclass_field(default_factory=set)
    unavailable: set = dataclass_field(default_factory=set)
    changing: set = dataclass_field(default_factory=set)  # Documents to ask for again at once.

    def change(self, page):
        """True only on the first visit after "Trocar os documentos"."""
        wanted = page in self.changing
        self.changing.discard(page)
        return wanted

    @property
    def manual(self):
        options = self.options
        return bool(options.manual_lean or options.amkl_config or options.math_policy or options.formal_cooperation)

    def documents(self):
        """The configuration files are asked for only when the command line did not name them."""
        if not self.manual:
            return ()
        return (*(() if self.options.amkl_config else ("amkl",)), *(() if self.options.math_policy else ("math",)))


def read_catalog(screen, session):
    if session.models is not None:
        return
    models, session.aliases, session.live, session.key = load_catalog(screen, session.root, session.key)
    if not session.live:
        models.extend(dict.fromkeys(model for model in session.choices.values() if model not in models))
    models = without_refused(models, session.refused, session.unavailable)
    session.choices, session.replaced, session.lost = resolve_selection(
        session.choices, models, session.aliases, SIDES)
    session.models = models


def page_key(screen, session, *, first):
    key = ask_key(screen, session.key or configured_key(),
                  hint="Enter confirma · Esc sai" if first else "Enter confirma · Esc volta")
    if key != session.key:
        session.key, session.models = key, None
        session.refused.clear()
        session.unavailable.clear()


def page_models(screen, session):
    read_catalog(screen, session)
    pick_models(screen, session.models, session.choices, aliases=session.aliases, live=session.live,
                replaced=session.replaced, rejected=tuple(session.choices[role] for role in session.lost))
    session.replaced, session.lost = {}, ()
    save_preset(session.root, session.choices, session.total, session.without)


def page_latex(screen, session):
    session.latex = ask_path(screen, "03  Fonte LaTeX", "Arquivo .tex do manuscrito", ".tex", strict=True,
                             current=session.latex, change=session.change("latex"))


def page_total(screen, session):
    session.total = ask_limit(screen, "Total de ciclos completos", total=True, previous=session.total)


def page_without(screen, session):
    session.without = ask_limit(screen, "Ciclos consecutivos sem novo champion para parar", previous=session.without)
    save_preset(session.root, session.choices, session.total, session.without)


def page_amkl(screen, session):
    session.amkl = ask_path(screen, "04  Configuração do ciclo", "JSON da configuração AMKL", ".json",
                            folder=session.latex.parent, current=session.amkl, change=session.change("amkl"))


def page_math(screen, session):
    session.math = ask_path(screen, "04  Configuração do ciclo", "JSON da política matemática atestada", ".json",
                            folder=session.amkl.parent, current=session.math, change=session.change("math"))


PAGES = {"models": page_models, "latex": page_latex, "total": page_total, "without": page_without,
         "amkl": page_amkl, "math": page_math}


def start_run(screen, session):
    """Freeze a new plan from the current answers and run it after INICIAR; never reuses an attempt."""
    read_catalog(screen, session)
    if session.lost:
        page_models(screen, session)
    options = session.options
    with TemporaryDirectory(prefix="loop-primer-entrada-") as temporary:
        directory = Path(temporary)
        try:
            stage_latex(directory, session.latex)
        except (TerminalError, IngestionError, OSError, ValueError) as error:
            raise DocumentError(f"Não foi possível usar {session.latex}: {error}") from error
        model_file = directory / "models.json"
        model_file.write_text(json.dumps(session.choices), encoding="utf-8")
        arguments = ["prepare", "--context-only", "--luna-models", str(model_file), "--source-dir", str(directory)]
        if session.manual:
            arguments += ["--amkl-config", str(session.amkl), "--math-policy", str(session.math)]
        arguments += ["--cycle-limit", str(session.total) if session.total is not None else "unlimited"]
        if session.maintenance_from:
            arguments += ["--maintenance-from", session.maintenance_from]
        if session.without is not None:
            arguments += ["--championless-limit", str(session.without)]
        if context_limit := getattr(options, "context_limit", None):
            arguments += ["--context-limit", str(context_limit)]
        if concurrency := getattr(options, "concurrency", None):
            arguments += ["--concurrency", str(concurrency)]
        if not session.manual:
            arguments += extension_arguments(options)
        if options.formal_cooperation:
            arguments += ["--formal-cooperation", "--formal-revisions", "3"]
        if not getattr(options, "no_maintenance", False):
            arguments += maintenance_arguments(session.models)
        return prepare_and_run(screen, arguments, session.key, session.total, session.without)


def describe_outcome(session, code, outcome, attempt):
    """Title, summary and suggested menu entry for a finished or refused run."""
    correction = outcome.get("terminal_correction")
    correction = correction if code != 0 and isinstance(correction, dict) else {}
    lines, suggested = [report_status(outcome, session.key)], "restart"
    if code == 0:
        lines, suggested = ["Run concluída" + (f" · decisão {outcome['action']}" if outcome.get("action") else "")], "models"
    title = "06  Resultado"
    if correction.get("field") in ("credential", "models"):
        is_key = correction["field"] == "credential"
        suggested = "key" if is_key else "models"
        title = "Chave recusada pelo OmniRoute" if is_key else "Modelo recusado pelo OmniRoute"
        lines = ["Informe outra chave." if is_key else "Revise os modelos selecionados."]
        names = correction.get("models", ())
        if not is_key:
            (session.unavailable if correction.get("provider_unavailable") is True else session.refused).update(names)
            if window := correction.get("context"):
                title = "O texto não cabe na janela do modelo"
                lines = [f"{', '.join(names)} aceita {window['limit']} tokens e a chamada precisa de cerca de "
                         f"{window['needed']}.", "Escolha um modelo com janela maior."]
            elif names:
                lines.append(f"Recusado: {', '.join(names)}")
        if correction.get("structured_output") is True:
            lines.append("O modelo não aceita o formato de resposta que a run exige.")
        if correction.get("provider_unavailable") is True:
            lines.append("O provedor não está configurado no OmniRoute.")
        if correction.get("after_dispatch") is True:
            lines.append("A chamada anterior pode ter sido contabilizada.")
    if attempt is None:
        return title if correction else "A run não foi preparada", lines, suggested
    lines.append(f"Tentativa preservada em {runner.RUNTIME_RELATIVE / attempt}")
    incident = outcome.get("maintenance") or {}
    if incident.get("diagnosis"):
        lines.append("Manutenção: " + report_status({"cause": incident["diagnosis"]["reason"]}, session.key))
    elif incident:
        lines.append(f"Manutenção: {incident['status']}")
    lines += [line for line in show_progress(attempt, 0) if not line.startswith(("Tempo", "Acompanhando", "Aguardando"))]
    return title, lines, suggested


def next_route(screen, session, title, lines, suggested, returned=None):
    """Ask what to do after a run. Returns the pages to visit, or None to leave."""
    entries = [("models", "Trocar os modelos", ("models",)),
               ("documents", "Trocar os documentos", ("latex", *session.documents())),
               ("restart", "Reiniciar a run do zero", ()),
               ("limits", "Mudar os limites de ciclos", ("total", "without")),
               ("key", "Trocar a chave do OmniRoute", ("key", "models"))]
    if returned is not None:
        attempt, disposition = returned
        entries.insert(0, ("return", f"Refazer a tarefa de {disposition['role']} devolvida pela manutenção", ()))
        suggested = "return"
    names = [name for name, _, _ in entries]
    try:
        curses.flushinp()  # Keys pressed while the run was on screen must not answer the menu.
    except curses.error:
        pass
    index = choose(screen, title, lines, [*(label for _, label, _ in entries), "Sair"], names.index(suggested))
    if index == len(entries):
        return None
    if names[index] == "return":
        session.maintenance_from = attempt
    elif names[index] in ("documents", "restart"):
        session.maintenance_from = None
    session.changing = set(entries[index][2]) if names[index] == "documents" else set()
    session.models = None
    return (*entries[index][2], "run")


def wizard(screen, options):
    curses.noecho()
    try:
        curses.curs_set(0)
        curses.set_escdelay(25)  # Esc is a navigation key; the default waits a full second.
    except curses.error:
        pass
    screen.keypad(True)
    root = runner.ROOT
    defaults = with_extension_models(json.loads((root / runner.LUNA_MODELS_FILE).read_bytes()))
    previous_models, previous_cycles = load_preset(root)
    session = Session(
        options, root, {role: previous_models.get(role, defaults[role]) for role in ROLE_IDS},
        previous_cycles.max_completed_cycles, previous_cycles.max_cycles_without_champion,
        getattr(options, "maintenance_from", None),
        amkl=selected_file(str(options.amkl_config)) if options.amkl_config else None,
        math=selected_file(str(options.math_policy)) if options.math_policy else None)
    route, position, menu = ("key", "models", "latex", "total", "without", *session.documents(), "run"), 0, None
    prepared, code = "", 0
    while True:
        page = route[position]
        try:
            if page == "key":
                page_key(screen, session, first=menu is None)
            elif page != "run":
                PAGES[page](screen, session)
            else:
                code, outcome, attempt = start_run(screen, session)
                disposition = (outcome.get("maintenance") or {}).get("disposition") or {}
                returned = ((attempt, disposition) if attempt is not None and disposition.get("action") == "return"
                            and session.maintenance_from is None else None)
                menu = (*describe_outcome(session, code, outcome, attempt), returned)
                position = -1
        except Cancelled as error:
            prepared = str(error) or prepared
            if position > 0:
                position -= 1
                continue
            if menu is None:
                raise Cancelled(prepared) from None
            position = -1
        except (TerminalError, IngestionError, runner.LocalCycleError, OSError, ValueError) as error:
            if page != "run" and menu is None:
                raise  # Before the first run there is nothing to go back to.
            code = 2
            message = report_status({"cause": str(error)}, session.key)
            menu = ("A run não foi concluída", [message],
                    "documents" if isinstance(error, DocumentError) else "restart", None)
            position = -1
        if position >= 0:
            position += 1
            continue
        chosen = next_route(screen, session, *menu)
        if chosen is None:
            return code
        route, position = chosen, 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="loop-primer", description="Configure e acompanhe uma tentativa no terminal.")
    parser.add_argument("--amkl-config", type=Path, help="JSON da configuração AMKL")
    parser.add_argument("--math-policy", type=Path, help="JSON da política matemática atestada")
    parser.add_argument("--manual-lean", action="store_true", help="solicitar os JSONs AMKL e política matemática")
    parser.add_argument("--formal-cooperation", action="store_true", help="preparar um apêndice com cooperação formal")
    parser.add_argument("--no-maintenance", action="store_true", help="executar sem o diagnóstico Terra")
    parser.add_argument("--maintenance-from", help="tentativa anterior com devolução")
    parser.add_argument("--context-limit", type=runner._positive_cycle_count,
                        help="janela de contexto declarada para --context-only (ADR-126)")
    parser.add_argument("--concurrency", type=runner._positive_cycle_count,
                        help="chamadas simultâneas por fase; 1 executa uma por vez (padrão: "
                             f"{runner.REVIEW_CONCURRENCY}, ADR-135)")
    parser.add_argument("--no-dynamic-tasks", action="store_true",
                        help="sem a análise de S70 e sem tarefas entre agentes (ADR-138)")
    parser.add_argument("--no-related-research", action="store_true",
                        help="sem a expansão de S60 por assuntos relacionados; nenhuma consulta externa (ADR-138)")
    parser.add_argument("--saturation-cycles", type=runner._positive_cycle_count,
                        help="ciclos seguidos sem melhoria que saturam o texto (padrão: 2)")
    parser.add_argument("--max-expansions", type=runner._positive_cycle_count,
                        help="ciclos de expansão por run antes de parar (padrão: 2)")
    parser.add_argument("--watch", metavar="ATTEMPT_ID",
                        help="acompanhar em modo animado (somente leitura) uma tentativa existente")
    options = parser.parse_args(argv)
    if options.watch:
        if runner.SAFE_ATTEMPT.fullmatch(options.watch) is None:
            parser.error("identificador de tentativa inválido")
        try:
            if sys.stdin.isatty() and sys.stdout.isatty():
                return visualizer.watch_curses(options.watch)
            return visualizer.watch_ansi(options.watch, follow=False)
        except KeyboardInterrupt:
            return 130
        except (OSError, ValueError, curses.error) as error:
            print(f"loop-primer: {error}", file=sys.stderr)
            return 2
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        parser.error("execute loop-primer em um terminal interativo")
    try:
        return curses.wrapper(wizard, options)
    except Cancelled as error:
        if str(error):
            print(error)
        return 0
    except (TerminalError, IngestionError, OSError, ValueError, curses.error) as error:
        print(f"loop-primer: {error}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
