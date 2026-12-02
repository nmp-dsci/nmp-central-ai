"""Check a feature-plan Lavish artifact against the plan standard (stdlib only).

Usage: uv run python check_plan.py <plan.html> [--ready]

Structure checks always run: all eleven sections present and in order, no TODO: left,
assumptions register non-empty, every slice has hypothesis / review path / gate.
--ready adds the definition-of-ready checks: no open decision forms, and no assumption
still pointing at a decision. Exit 0 when clean, 1 with one line per failure.
"""

from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path

SECTIONS = [f"{n:02d}" for n in range(11)]
SLICE_FIELDS = ("hypothesis", "review-path", "gate")


class PlanParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.sections: list[str] = []
        self.slices: dict[str, dict[str, str]] = {}
        self.open_decisions = 0
        self.assumption_rows: list[str] = []
        self._slice: str | None = None
        self._field: str | None = None
        self._in_assumptions = False
        self._in_tbody = False
        self._row: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if sec := a.get("data-plan-section"):
            self.sections.append(sec)
        if sl := a.get("data-slice"):
            self._slice = sl
            self.slices[sl] = {}
        if (f := a.get("data-field")) and self._slice:
            self._field = f
            self.slices[self._slice][f] = ""
        if tag == "form" and a.get("data-lavish-question"):
            self.open_decisions += 1
        if tag == "table" and a.get("id") == "assumptions":
            self._in_assumptions = True
        if self._in_assumptions and tag == "tbody":
            self._in_tbody = True
        if self._in_tbody and tag == "tr":
            self._row = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "dd":
            self._field = None
        if tag == "article":
            self._slice = None
        if self._in_tbody and tag == "tr" and self._row is not None:
            self.assumption_rows.append(" ".join(self._row))
            self._row = None
        if tag == "tbody":
            self._in_tbody = False
        if tag == "table":
            self._in_assumptions = False

    def handle_data(self, data: str) -> None:
        if self._slice and self._field:
            self.slices[self._slice][self._field] += data
        if self._row is not None:
            self._row.append(data.strip())


def check(path: Path, ready: bool) -> list[str]:
    html = path.read_text(encoding="utf-8")
    p = PlanParser()
    p.feed(html)
    errors: list[str] = []

    missing = [s for s in SECTIONS if s not in p.sections]
    if missing:
        errors.append(f"missing sections: {', '.join('§' + s for s in missing)}")
    present = [s for s in p.sections if s in SECTIONS]
    if present != sorted(present) or len(present) != len(set(present)):
        errors.append(f"sections out of order or duplicated: {present}")

    todos = html.count("TODO:")
    if todos:
        errors.append(f"{todos} TODO: marker(s) left")

    if not p.slices:
        errors.append("§05 has no slices (data-slice)")
    for name, fields in p.slices.items():
        for f in SLICE_FIELDS:
            if not fields.get(f, "").strip():
                errors.append(f"slice {name}: empty {f}")

    if not p.assumption_rows:
        errors.append("§08 assumptions register is empty")

    if ready:
        if p.open_decisions:
            errors.append(f"not ready: {p.open_decisions} open decision(s) in §09")
        pending = [r for r in p.assumption_rows if "→ D" in r or "-> D" in r]
        if pending:
            errors.append(f"not ready: {len(pending)} assumption(s) still waiting on a decision")
    return errors


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    errors = check(Path(args[0]), ready="--ready" in argv)
    for e in errors:
        print(f"FAIL {e}")
    if not errors:
        print("OK plan structure" + (" and definition of ready" if "--ready" in argv else ""))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
