"""ADR-138: check the purely numeric equalities written in a manuscript.

A wrong product is decided here, exactly, instead of by a model. Only expressions made of
integers, decimals and ``+ - * / ^`` in LaTeX spelling are read; anything else is ignored.
A chain that holds proves nothing beyond itself.
"""
from __future__ import annotations

from fractions import Fraction
import re
from typing import Iterator

MAX_EXPRESSION = 400
MAX_EXPONENT = 64
MAX_BITS = 4096

_MATH = re.compile(
    r"(?<!\\)\$\$(?P<a>.+?)(?<!\\)\$\$|(?<!\\)\$(?P<b>.+?)(?<!\\)\$|\\\[(?P<c>.+?)\\\]|\\\((?P<d>.+?)\\\)"
    r"|\\begin\{(?P<env>equation|align|gather|multline|aligned|eqnarray)\*?\}(?P<e>.+?)\\end\{(?P=env)\*?\}", re.S)
_TOKEN = re.compile(r"\s*(?:(\d+(?:\.\d+)?)|(\\frac|\\cdot|\\times|\\div|[-+*/^(){}]))")
_SPACING = re.compile(r"\\(?:left|right|displaystyle|quad|qquad|[,;:! ])|~|&")
_NUMBER_GROUP = re.compile(r"(?<=\d)(?:\{,\}|\\,)(?=\d{3}(?!\d))")
# 1.260 is 1260 in Portuguese and 1.26 in English: the text alone does not say which.
_AMBIGUOUS = re.compile(r"[1-9]\d{0,2}\.\d{3}\Z")
_LABEL = re.compile(r"\\(?:label|tag)\*?\{[^}]*\}|\\(?:nonumber|notag)")


class _Unreadable(ValueError):
    pass


def _bounded(value: Fraction) -> Fraction:
    if max(value.numerator.bit_length(), value.denominator.bit_length()) > MAX_BITS:
        raise _Unreadable
    return value


class _Reader:
    """Recursive descent over a closed token set; it never evaluates text as code."""

    def __init__(self, text: str):
        self.tokens: list[str] = []
        position = 0
        text = text.strip()
        while position < len(text):
            match = _TOKEN.match(text, position)
            if match is None:
                raise _Unreadable
            self.tokens.append(match[1] or match[2])
            position = match.end()
        self.at = 0

    def _next(self) -> str | None:
        return self.tokens[self.at] if self.at < len(self.tokens) else None

    def _take(self, expected: str | None = None) -> str:
        token = self._next()
        if token is None or (expected is not None and token != expected):
            raise _Unreadable
        self.at += 1
        return token

    def value(self) -> Fraction:
        result = self._sum()
        if self._next() is not None:
            raise _Unreadable
        return result

    def _sum(self) -> Fraction:
        sign = self._take() if self._next() in ("+", "-") else "+"
        result = self._product() * (-1 if sign == "-" else 1)
        while self._next() in ("+", "-"):
            sign = self._take()
            term = self._product()
            result = _bounded(result - term if sign == "-" else result + term)
        return result

    def _product(self) -> Fraction:
        result = self._power()
        while (token := self._next()) is not None and token not in ("+", "-", ")", "}"):
            if token in ("*", "/", "\\cdot", "\\times", "\\div"):
                self._take()
            elif token not in ("(", "\\frac"):  # "2 3" is not a product anyone writes.
                raise _Unreadable
            factor = self._power()
            if token in ("/", "\\div"):
                if not factor:
                    raise _Unreadable
                result = _bounded(result / factor)
            else:
                result = _bounded(result * factor)
        return result

    def _power(self) -> Fraction:
        base = self._atom()
        if self._next() != "^":
            return base
        self._take()
        token = self._take()
        if token == "{":
            exponent = self._sum()
            self._take("}")
        elif token.isdigit():
            # TeX superscripts take one character: 2^10 prints as 2¹0.
            if len(token) != 1:
                raise _Unreadable
            exponent = Fraction(token)
        else:
            raise _Unreadable
        if exponent.denominator != 1 or abs(exponent) > MAX_EXPONENT or (not base and exponent < 0):
            raise _Unreadable
        return _bounded(base ** int(exponent))

    def _atom(self) -> Fraction:
        token = self._take()
        if token == "\\frac":
            parts = []
            for _ in range(2):
                self._take("{")
                parts.append(self._sum())
                self._take("}")
            if not parts[1]:
                raise _Unreadable
            return _bounded(parts[0] / parts[1])
        if token in ("(", "{"):
            result = self._sum()
            self._take(")" if token == "(" else "}")
            return result
        if not token[0].isdigit() or _AMBIGUOUS.fullmatch(token):
            raise _Unreadable
        return _bounded(Fraction(token))


def evaluate(expression: str) -> Fraction | None:
    """Exact value of a numeric LaTeX expression, or None when it is not one."""
    if len(expression) > MAX_EXPRESSION:
        return None
    text = _SPACING.sub(" ", _NUMBER_GROUP.sub("", expression)).strip().rstrip(".,;")
    if not text:
        return None
    try:
        return _Reader(text).value()
    except (_Unreadable, RecursionError):
        return None


def _formulas(source: str) -> Iterator[tuple[int, str]]:
    # Comments become spaces so offsets still give the physical line.
    code = re.sub(r"(?<!\\)%[^\n]*", lambda match: " " * len(match[0]), source)
    for match in _MATH.finditer(code):
        name = next(key for key in "abcde" if match[key] is not None)
        start = match.start(name)
        for row in re.finditer(r"(?:(?!\\\\).)+", match[name], re.S):
            yield start + row.start(), row[0]


def equalities(source: str) -> list[tuple[int, str, bool]]:
    """``(line, "left = right", holds)`` for every pair of numeric neighbours in a chain."""
    found = []
    for offset, formula in _formulas(source):
        formula = _LABEL.sub(lambda match: " " * len(match[0]), formula)
        sides = [(match.start(), match[0]) for match in re.finditer(r"[^=]+", formula)]
        for (_, left), (start, right) in zip(sides, sides[1:]):
            # `<=` and `\neq` leave a relation at the end of the left side, so it is unreadable.
            a, b = evaluate(left), evaluate(right)
            if a is None or b is None:
                continue
            if all(re.fullmatch(r"\s*\d+\s*", side) for side in (left, right)) and a != b:
                continue  # Two bare numbers are a split chain such as "x = 3 = ..." cut by text.
            text = " ".join(f"{left.strip()} = {right.strip().rstrip('.,;')}".split())
            found.append((source.count("\n", 0, offset + start) + 1, text, a == b))
    return found
