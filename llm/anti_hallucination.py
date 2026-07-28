"""Anti-hallucination validator for LLM answers.

Use case: an LLM drafts an analytical summary from a data packet. Before we trust
it, we check that every number and date it mentions actually appears in the source
context — i.e. the model did not invent figures. Returns the unverified claims.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_NUMBER = re.compile(r"\d[\d\s., ]*\d|\d")
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}|\d{2}\.\d{2}\.\d{4}")


def _to_float(raw: str) -> float | None:
    """Normalize a human-written number ('18 386 124', '4,99') to a float."""
    s = raw.replace(" ", "").replace(" ", "").replace(",", ".")
    if s.count(".") > 1:  # thousands separators, e.g. 1.234.567
        head, _, tail = s.rpartition(".")
        s = head.replace(".", "") + "." + tail
    try:
        return float(s)
    except ValueError:
        return None


def _numbers(text: str) -> set[float]:
    out: set[float] = set()
    for m in _NUMBER.finditer(text):
        f = _to_float(m.group())
        if f is not None:
            out.add(round(f, 4))
    return out


@dataclass
class Report:
    verified: list[str] = field(default_factory=list)
    unverified: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.unverified


def validate(answer: str, source: str) -> Report:
    """Check every number/date token in `answer` is present in `source`."""
    rep = Report()
    src_nums = _numbers(source)
    src_dates = set(_DATE.findall(source))

    date_spans: list[tuple[int, int]] = []
    for m in _DATE.finditer(answer):
        tok = m.group()
        (rep.verified if tok in src_dates else rep.unverified).append(tok)
        date_spans.append(m.span())

    for m in _NUMBER.finditer(answer):
        if any(start <= m.start() < end for start, end in date_spans):
            continue  # digits that belong to an already-checked date
        f = _to_float(m.group())
        if f is None:
            continue
        (rep.verified if round(f, 4) in src_nums else rep.unverified).append(m.group().strip())

    return rep
