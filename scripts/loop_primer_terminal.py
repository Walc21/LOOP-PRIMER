#!/usr/bin/env python3
"""Configure and monitor an explicitly authorized article-loop attempt in a TTY."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import curses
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


ROLE_IDS = (*runner.WORKER_ROLES, *runner.AMKL_REVIEW_ROLES)
ROLE_GROUPS = {
    **{f"W1{i}": "S10 Estrut." for i in (1, 2, 3)},
    **{f"W2{i}": "S20 Verif.M" for i in (1, 2, 3)},
    **{f"W3{i}": "S30 Fortal." for i in (1, 2, 3)},
    **{f"W4{i}": "S40 Textual" for i in (1, 2, 3)},
    **{f"W5{i}": "S50 Format." for i in (1, 2, 3)},
    "juror-math": "Júri Cego",
    "juror-contrib": "Júri Cego",
    "juror-clarity": "Júri Cego",
    "meta-reviewer": "Meta-Rev.",
}
# Offline list, used only while the gateway cannot be read (ADR-128).
CATALOG = Path("docs/examples/omniroute-terminal-models.json")
SIDES = (runner.WORKER_ROLES, runner.AMKL_REVIEW_ROLES)
PRESET = Path("runtime/loop-primer-preset.json")
API_KEY_ENV = "OMNIROUTE_API_KEY"
_DOTENV_KEY = re.compile(r"^\s*(?:export[ \t]+)?OMNIROUTE_API_KEY[ \t]*=(.*)$")
STOP_LABELS = {
    "max_started_cycles": "limite de ciclos iniciados",
    "max_completed_cycles": "limite total de ciclos",
    "max_cycles_without_champion": "limite de ciclos sem champion",
}


class TerminalError(RuntimeError):
    pass


class Cancelled(TerminalError):
    pass


def draw(screen, title, lines, footer=""):
    screen.erase()
    height, width = screen.getmaxyx()
    if height < 5 or width < 3:
        return
    screen.addnstr(0, 0, "LOOP-PRIMER", width - 1, curses.A_BOLD)
    screen.addnstr(2, 0, title, width - 1, curses.A_BOLD)
    for row, line in enumerate(lines[:height - 5], start=3):
        screen.addnstr(row, 0, line, width - 1)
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
        draw(screen, title, [label, "> " + value, *lines[line_offset:]], hint or "Enter confirma · Esc sai")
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


def ask_key(screen, existing=None):
    label = ("Chave de API configurada. Enter mantém a atual ou digite outra"
             if existing else "Chave de API do OmniRoute")
    while True:
        value = field(screen, "01  OmniRoute", label, secret=True)
        if value == "" and existing:
            return existing
        if credential_usable(value):
            return value
        notice(screen, "01  OmniRoute", ["Digite uma chave válida, sem espaços."])


def load_preset(root):
    try:
        path = runner._contained(root, PRESET)
        preset = json.loads(_read_private_input(path, 4096))
        if (not isinstance(preset, dict) or set(preset) != {"models", "cycle_policy"}
                or not isinstance(preset["models"], dict) or set(preset["models"]) != set(ROLE_IDS)):
            raise ValueError("invalid preset")
        for model in preset["models"].values():
            luna_model_group(model)
        return preset["models"], runner.CyclePolicy.from_document(preset["cycle_policy"])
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


def filter_models(models, query):
    needle = query.strip().casefold()
    if not needle:
        return list(models)
    tokens = needle.split()
    return [model for model in models if all(token in model.casefold() for token in tokens)]


def choose_model_from_catalog(screen, role, models, current, *, rejected=()):
    query = ""
    cursor = models.index(current) if current in models else 0
    while True:
        filtered = filter_models(models, query)
        if filtered:
            cursor = min(max(0, cursor), len(filtered) - 1)
        else:
            cursor = 0
        height = screen.getmaxyx()[0]
        if height < 9:
            draw(screen, f"02  Catálogo para {role}", ["Aumente a altura do terminal."])
        else:
            visible = max(1, height - 8)
            offset = min(max(0, cursor - visible + 1), max(0, len(filtered) - visible))
            rows = []
            if filtered:
                for idx in range(offset, min(len(filtered), offset + visible)):
                    model = filtered[idx]
                    marker = ">" if idx == cursor else " "
                    tag = "  [atual]" if model == current else ""
                    if model in rejected:
                        tag += "  [recusado]"
                    rows.append(f"{marker} {idx + 1:>2d}/{len(filtered):<2d}  {model}{tag}")
            else:
                rows.append("  Nenhum modelo encontrado para o filtro digitado.")
            header = [f"Filtro: {query or '(digite para filtrar, ex.: luna, terra, xhigh)'}",
                      f"Opções disponíveis: {len(filtered)}/{len(models)}"]
            draw(screen, f"02  Escolher modelo · {role} ({ROLE_GROUPS.get(role, '')})",
                 [*header, *rows],
                 "↑↓ Navegar  PgUp/PgDn Pág.  Digite p/ filtrar  Ctrl+U Limpar  Enter Selecionar  Esc Voltar")
        key = screen.get_wch()
        if key == "\x1b":
            return None
        if key in ("\n", "\r", curses.KEY_ENTER):
            if filtered:
                return filtered[cursor]
            continue
        if key == "\x15":
            query = ""
            cursor = 0
        elif key in (curses.KEY_BACKSPACE, "\x7f", "\b"):
            query = query[:-1]
            cursor = 0
        elif key == curses.KEY_UP and filtered:
            cursor = (cursor - 1) % len(filtered)
        elif key == curses.KEY_DOWN and filtered:
            cursor = (cursor + 1) % len(filtered)
        elif key in (curses.KEY_PPAGE, curses.KEY_NPAGE) and filtered:
            page = max(1, screen.getmaxyx()[0] - 8)
            step = page if key == curses.KEY_NPAGE else -page
            cursor = min(len(filtered) - 1, max(0, cursor + step))
        elif isinstance(key, str) and key.isprintable() and len(query) < 64:
            query += key
            cursor = 0


def pick_models(screen, models, choices, *, aliases=None, live=False, rejected=(), replaced=None):
    replaced = dict(replaced or {})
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
            draw(screen, "02  Modelos por papel",
                 [f"Papel {active + 1}/{len(ROLE_IDS)}  ·  {len(models)} modelos {'disponíveis agora' if live else 'na lista offline'}",
                  *rows, problem],
                 "↑↓ Papel  ←→ Modelo  Espaço/L Lista  M ID  P Todos workers  A Toda avaliação  Enter Avançar  Esc Sair")
        key = screen.get_wch()
        if key == "\x1b":
            raise Cancelled()
        role = ROLE_IDS[active]
        if key in (curses.KEY_UP, curses.KEY_DOWN):
            active = (active + (1 if key == curses.KEY_DOWN else -1)) % len(ROLE_IDS)
        elif key in (curses.KEY_LEFT, curses.KEY_RIGHT):
            direction = 1 if key == curses.KEY_RIGHT else -1
            current = choices[role]
            index = models.index(current) if current in models else 0
            choices[role] = models[(index + direction) % len(models)]
            replaced.pop(role, None)
        elif key in (" ", "l", "L"):
            chosen = choose_model_from_catalog(screen, role, models, choices[role], rejected=rejected)
            if chosen is not None:
                choices[role] = chosen
                replaced.pop(role, None)
                problem = ""
        elif key in ("m", "M"):
            custom = field(screen, "02  Modelo personalizado",
                           f"Informe <provedor>/<modelo> para {role}", initial=choices[role]).strip()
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
            group = runner.WORKER_ROLES if key.lower() == "p" else runner.AMKL_REVIEW_ROLES
            choices.update(dict.fromkeys(group, choices[role]))
            for item in group:
                replaced.pop(item, None)
        elif key in ("\n", "\r", curses.KEY_ENTER):
            production = {luna_model_group(choices[item]) for item in runner.WORKER_ROLES}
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


def ask_path(screen, title, label, suffix, *, folder=None, strict=False):
    """Choose a file in the desktop window, or type its path when that is not possible."""
    folder = folder or next((path for path in (runner.ROOT / "manuscritos", Path.home()) if path.is_dir()), Path("/"))
    typing = file_dialog() is None
    problem = ""
    while True:
        if typing:
            value = field(screen, title, f"Caminho: {label}", lines=[problem] if problem else ())
        else:
            value = browse_file(screen, title, label, suffix, folder)
            if value is None:
                typing, problem = True, "A janela de arquivos não abriu. Digite o caminho."
                continue
        if value:
            try:
                path = selected_file(value)
                if strict and path.suffix.lower() != suffix:
                    raise TerminalError(f"Selecione um arquivo {suffix}.")
                return path
            except TerminalError as error:
                problem = str(error)
        elif not typing:
            problem = "Nenhum arquivo selecionado."
        if typing:
            continue
        draw(screen, title, [label, "", problem], "Enter abre a janela  ·  D digita o caminho  ·  Esc sai")
        key = None
        while key not in ("\n", "\r", curses.KEY_ENTER, "d", "D", "\x1b"):
            key = screen.get_wch()
        if key == "\x1b":
            raise Cancelled()
        typing = key in ("d", "D")
        problem = ""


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
    hint = ("Em branco: sem teto de ciclos  ·  Ctrl+U limpa  ·  Enter confirma"
            if total else "Em branco: sem limite por sequência  ·  Ctrl+U limpa  ·  Enter confirma")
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
    confirmation = field(screen, "05  Autorizar execução", "Digite INICIAR para autorizar as chamadas ao OmniRoute",
                         lines=summary, scroll_lines=True, hint="Enter confirma · PgUp/PgDn revê o plano · Esc sai")
    if confirmation != "INICIAR":
        raise Cancelled(f"Tentativa preparada: {attempt}")
    code, outcome = run_child(screen, "06  Execução", ["run", "--attempt-id", attempt, "--plan-sha256", digest],
                              key, attempt=attempt)
    return code, outcome, attempt


def wizard(screen, options):
    curses.noecho()
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    screen.keypad(True)
    key = ask_key(screen, configured_key())

    root = runner.ROOT
    models, aliases, live, key = load_catalog(screen, root, key)
    defaults = json.loads((root / runner.LUNA_MODELS_FILE).read_bytes())
    previous_models, previous_cycles = load_preset(root)
    choices = {role: previous_models.get(role, defaults[role]) for role in ROLE_IDS}
    if not live:
        models.extend(dict.fromkeys(model for model in choices.values() if model not in models))
    choices, replaced, lost = resolve_selection(choices, models, aliases, SIDES)
    pick_models(screen, models, choices, aliases=aliases, live=live, replaced=replaced,
                rejected=tuple(choices[role] for role in lost))
    refused, unavailable = set(), set()

    latex = ask_path(screen, "03  Fonte LaTeX", "Arquivo .tex do manuscrito", ".tex", strict=True)
    total = ask_limit(screen, "Total de ciclos completos", total=True, previous=previous_cycles.max_completed_cycles)
    without = ask_limit(screen, "Ciclos consecutivos sem novo champion para parar",
                        previous=previous_cycles.max_cycles_without_champion)
    save_preset(root, choices, total, without)
    manual = options.manual_lean or options.amkl_config or options.math_policy or options.formal_cooperation
    if manual:
        amkl = selected_file(str(options.amkl_config)) if options.amkl_config else ask_path(
            screen, "04  Configuração do ciclo", "JSON da configuração AMKL", ".json", folder=latex.parent)
        math = selected_file(str(options.math_policy)) if options.math_policy else ask_path(
            screen, "04  Configuração do ciclo", "JSON da política matemática atestada", ".json", folder=amkl.parent)
        formalization = ["--amkl-config", str(amkl), "--math-policy", str(math)]
    else:
        formalization = []

    with TemporaryDirectory(prefix="loop-primer-entrada-") as temporary:
        directory = Path(temporary)
        stage_latex(directory, latex)
        model_file = directory / "models.json"
        arguments = ["prepare", "--context-only", "--luna-models", str(model_file), "--source-dir", str(directory),
                     *formalization,
                     "--cycle-limit", str(total) if total is not None else "unlimited"]
        if previous := getattr(options, "maintenance_from", None):
            arguments += ["--maintenance-from", previous]
        if without is not None:
            arguments += ["--championless-limit", str(without)]
        if context_limit := getattr(options, "context_limit", None):
            arguments += ["--context-limit", str(context_limit)]
        if options.formal_cooperation:
            arguments += ["--formal-cooperation", "--formal-revisions", "3"]
        while True:
            model_file.write_text(json.dumps(choices), encoding="utf-8")
            maintenance = [] if getattr(options, "no_maintenance", False) else maintenance_arguments(models)
            code, outcome, attempt = prepare_and_run(screen, [*arguments, *maintenance], key, total, without)
            correction = outcome.get("terminal_correction")
            incident = outcome.get("maintenance") or {}
            disposition = incident.get("disposition") or {}
            if attempt is not None and disposition.get("action") == "return" and "--maintenance-from" not in arguments:
                diagnosis = report_status({"cause": incident["diagnosis"]["reason"]}, key)
                try:
                    answer = field(screen, "07  Devolução da manutenção",
                                   f"{disposition['role']} pode refazer a tarefa para {disposition['reviewer']}.",
                                   lines=textwrap.wrap(diagnosis, max(1, screen.getmaxyx()[1] - 2)),
                                   scroll_lines=True, hint="Digite REFAZER para preparar outra tentativa · Enter encerra")
                except Cancelled:
                    answer = ""
                if answer == "REFAZER":
                    arguments += ["--maintenance-from", attempt]
                    continue
            if code == 0 or not isinstance(correction, dict) or correction.get("field") not in ("credential", "models"):
                break
            is_key = correction["field"] == "credential"
            lines = ["Informe outra chave." if is_key else "Revise os modelos selecionados."]
            if correction.get("provider_unavailable") is True:
                lines.append(f"O provedor de {', '.join(correction['models'])} não está configurado no OmniRoute.")
            if attempt is not None:
                lines.append(f"Tentativa preservada  {attempt}")
            if correction.get("after_dispatch") is True:
                lines.append("A chamada anterior pode ter sido contabilizada.")
            lines.append("A correção será aplicada a uma nova tentativa.")
            notice(screen, "Chave recusada pelo OmniRoute" if is_key else "Modelo recusado pelo OmniRoute", lines)
            if is_key:
                key = ask_key(screen)
            else:
                (unavailable if correction.get("provider_unavailable") is True else refused).update(
                    correction.get("models", ()))
                models, aliases, live, key = load_catalog(screen, root, key)
                models = without_refused(models, refused, unavailable)
                choices, replaced, lost = resolve_selection(choices, models, aliases, SIDES)
                pick_models(screen, models, choices, aliases=aliases, live=live, replaced=replaced,
                            rejected=tuple(choices[role] for role in lost))
                save_preset(root, choices, total, without)
    if attempt is None:
        raise TerminalError(report_status(outcome, key))
    progress = show_progress(attempt, 0)
    incident = outcome.get("maintenance") or {}
    maintenance_summary = []
    if incident.get("diagnosis"):
        maintenance_summary = [report_status({"cause": incident["diagnosis"]["reason"]}, key)]
    elif incident:
        maintenance_summary = ["Manutenção  " + incident["status"]]
    notice(screen, "06  Resultado", [report_status(outcome, key), str(runner.RUNTIME_RELATIVE / attempt),
                                     *maintenance_summary,
                                     *[line for line in progress if not line.startswith(("Tempo", "Acompanhando"))]])
    return code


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
