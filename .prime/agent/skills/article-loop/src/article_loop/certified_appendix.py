"""Render the certified S30 proof closure without changing the proved source."""

from pathlib import Path
import textwrap
from typing import Any, Mapping

from .claim_source import single_file_source_hash
from .synthesis import IntegrityError, _contained, _regular


ANCHOR_VERIFIER = "program:lean-statement-anchor-v1"
PAPER = "latex-source/paper.tex"
_END = b"\\end{document}\n"


def statement_anchor(statement: str) -> str:
    if (not 1 <= len(statement) <= 110 or not statement.isascii()
            or any(not " " <= char <= "~" or char == "\\" for char in statement)):
        raise IntegrityError("appendix requires one literal ASCII Lean statement")
    return "\\begin{verbatim}\n" + statement + "\n\\end{verbatim}"


def validate_baseline(source: bytes, registration: Mapping[str, Any]) -> None:
    anchor = registration["source_anchor"]
    text = source.decode("utf-8")
    lines = text.splitlines(keepends=True)
    offset = sum(map(len, lines[:anchor["line"] - 1]))
    excerpt = anchor["excerpt"]
    if (anchor["path"] != PAPER or text.find(excerpt) != offset
            or text.find(excerpt, offset + 1) != -1
            or single_file_source_hash("paper.tex", source) != registration["source_sha256"][0]):
        raise IntegrityError("appendix baseline differs from the registered Lean statement or source")
    if not source.endswith(_END) or source.count(_END) != 1:
        raise IntegrityError("appendix requires a unique final document terminator")


def original_manuscript(previous: Path, registration: Mapping[str, Any]) -> bytes:
    path = _contained(previous, PAPER, True)
    if _regular(path).st_size > 131_072 or list(path.parent.iterdir()) != [path]:
        raise IntegrityError("appendix requires a bounded, single-file LaTeX source")
    source = path.read_bytes()
    validate_baseline(source, registration)
    return source


def _verbatim_lines(value: str) -> str:
    # Escape control characters, backslashes and Unicode before insertion,
    # including any spelling of a LaTeX verbatim terminator.
    escaped = "".join(char if char == "\n" or (" " <= char <= "~" and char != "\\")
                      else f"[U+{ord(char):04X}]" for char in value)
    return "\n".join("\n".join(textwrap.wrap(line, width=86, replace_whitespace=False,
                                            drop_whitespace=False)) for line in escaped.splitlines())


def expanded_manuscript(source: bytes, declarations: list[dict[str, str]]) -> bytes:
    if not source.endswith(_END) or len(declarations) != 3:
        raise IntegrityError("appendix requires the original source and three checked declarations")
    prelude = (
        "\n\\section{Apêndice formal}\n"
        "As duas primeiras declarações registram os resultados auxiliares. "
        "A terceira reúne ambos em uma formalização da proposição do texto. "
        "Os termos abaixo foram verificados pelo kernel do Lean. "
        "A sequência U+ seguida de dígitos identifica um caractere Unicode.\n"
    )
    snippets = []
    for row in declarations:
        code = f"theorem {row['name']} :\n{row['statement']} :=\n{row['proof']}"
        snippets.append("{\\small\n\\begin{verbatim}\n" + _verbatim_lines(code)
                        + "\n\\end{verbatim}\n}\n")
    return source[:-len(_END)] + (prelude + "".join(snippets)).encode("utf-8") + _END
