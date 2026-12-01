"""One table, written three ways: Markdown, LaTeX (booktabs) and CSV.

The report is built from tables that a script fills from the saved results. Keeping one
object per table means the Markdown in the repository, the LaTeX in the paper and the CSV
for a spreadsheet can never disagree with each other.

Cells are plain text. Text between backticks is code (a condition name such as
`strict-scope`) and is set in a typewriter face in LaTeX.
"""

from __future__ import annotations

import csv
import io
from collections.abc import Sequence
from dataclasses import dataclass, field

_LATEX = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    "<": r"\textless{}",
    ">": r"\textgreater{}",
}


def latex_text(text: str) -> str:
    """Escape text for LaTeX; backtick-quoted spans become `\\texttt{...}`."""
    parts = text.split("`")
    if len(parts) % 2 == 0:  # an unpaired backtick: nothing is code
        return "".join(_LATEX.get(ch, ch) for ch in text)
    out: list[str] = []
    for index, part in enumerate(parts):
        escaped = "".join(_LATEX.get(ch, ch) for ch in part)
        out.append(rf"\texttt{{{escaped}}}" if index % 2 else escaped)
    return "".join(out)


@dataclass
class Table:
    key: str  # file stem and LaTeX label, e.g. "leaks"
    title: str
    columns: list[str]
    rows: list[list[str]] = field(default_factory=list)
    note: str = ""

    def add(self, *cells: object) -> None:
        if len(cells) != len(self.columns):
            raise ValueError(
                f"table {self.key}: a row has {len(cells)} cells for {len(self.columns)} columns"
            )
        self.rows.append([str(cell) for cell in cells])

    def to_markdown(self) -> str:
        def line(cells: list[str]) -> str:
            return "| " + " | ".join(cell.replace("|", "\\|") for cell in cells) + " |"

        out = [f"**{self.title}**", "", line(self.columns), "|" + "---|" * len(self.columns)]
        out += [line(row) for row in self.rows]
        if self.note:
            out += ["", self.note]
        return "\n".join(out) + "\n"

    def to_latex(self) -> str:
        def line(cells: list[str]) -> str:
            return " & ".join(latex_text(cell) for cell in cells) + r" \\"

        out = [
            r"\begin{table}[t]",
            r"\centering",
            rf"\caption{{{latex_text(self.title)}}}",
            rf"\label{{tab:{self.key}}}",
            rf"\begin{{tabular}}{{{'l' * len(self.columns)}}}",
            r"\toprule",
            line(self.columns),
            r"\midrule",
            *[line(row) for row in self.rows],
            r"\bottomrule",
            r"\end{tabular}",
        ]
        if self.note:
            out.append(rf"\par\smallskip\footnotesize {latex_text(self.note)}")
        out.append(r"\end{table}")
        return "\n".join(out) + "\n"

    def to_csv(self) -> str:
        buffer = io.StringIO()
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(self.columns)
        writer.writerows(self.rows)
        return buffer.getvalue()


class Report:
    """The tables in order, with the Markdown that goes between them."""

    def __init__(self) -> None:
        self.md: list[str] = []
        self.tables: list[Table] = []

    def heading(self, text: str, level: int = 2) -> None:
        self.md += [f"{'#' * level} {text}", ""]

    def text(self, *paragraphs: str) -> None:
        for paragraph in paragraphs:
            self.md += [paragraph, ""]

    def bullets(self, title: str, items: Sequence[str]) -> None:
        if title:
            self.md += [f"**{title}**", ""]
        self.md += [*[f"- {item}" for item in items], ""]

    def table(self, table: Table, empty: str = "") -> None:
        """Add a table. One with no rows is left out; `empty` is then written in its place."""
        if table.rows:
            self.tables.append(table)
            self.md += [table.to_markdown()]
        elif empty:
            self.md += [empty, ""]
