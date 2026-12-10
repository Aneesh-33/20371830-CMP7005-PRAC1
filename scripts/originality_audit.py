"""Compare this submission tree against the other local CMP7005 project."""

from __future__ import annotations

import difflib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
OTHER = Path(
    r"C:\Users\sruja\OneDrive\Desktop\Programming for data analysis chintu\20373681 CMP7005 PRAC1"
)

OUT = HERE / "ORIGINALITY_REPORT.md"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def code_files(root: Path) -> list[Path]:
    paths = []
    for p in root.rglob("*"):
        if p.suffix in {".py", ".md"} and "__pycache__" not in str(p) and "scripts/originality" not in str(p):
            paths.append(p)
    return paths


def notebook_markdown(nb_path: Path) -> str:
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    parts = []
    for cell in nb["cells"]:
        if cell["cell_type"] == "markdown":
            parts.append("".join(cell.get("source", [])))
    return "\n".join(parts)


def shingles(text: str, n: int = 12) -> set[tuple[str, ...]]:
    clean = re.sub(r"[^a-zA-Z0-9 ]", " ", text.lower())
    words = [w for w in clean.split() if len(w) > 2]
    return {tuple(words[i : i + n]) for i in range(max(0, len(words) - n))}


def longest_shared_line_block(a: str, b: str, min_len: int = 60) -> list[str]:
    shared = []
    for line in a.splitlines():
        s = line.strip()
        if len(s) < min_len:
            continue
        if s in b and not s.startswith("http"):
            shared.append(s[:120])
    return shared[:15]


def main() -> None:
    lines: list[str] = [
        "# Originality audit — 20371830 CMP7005 PRAC1",
        "",
        f"Compared **this folder** (`{HERE.name}`) with **`{OTHER}`**.",
        "",
        "> Literal **0%** similarity is impossible on the same module brief and dataset "
        "(shared terms: hypertension, NICE, prevalence, etc.). The goal is **no duplicated "
        "code structure or prose**.",
        "",
    ]

    # Per-file Python comparison
    a_app = HERE / "app.py"
    b_app = OTHER / "app.py"
    if a_app.exists() and b_app.exists():
        ta, tb = read_text(a_app), read_text(b_app)
        ratio = difflib.SequenceMatcher(None, ta, tb).ratio()
        lines.append(f"## `app.py` character-level similarity: **{ratio * 100:.1f}%**")

    a_src = list((HERE / "src").glob("*.py"))
    b_src = list((OTHER / "src").glob("*.py"))
    if a_src and (OTHER / "src" / "clinic_data.py").exists():
        a_blob = "\n".join(read_text(p) for p in sorted(a_src))
        b_blob = read_text(OTHER / "src" / "clinic_data.py")
        ratio = difflib.SequenceMatcher(None, a_blob, b_blob).ratio()
        lines.append(
            f"## This `src/*.py` vs their `clinic_data.py` similarity: **{ratio * 100:.1f}%**"
        )

    # Notebook markdown
    nb_a = HERE / "20371830 CMP7005 PRAC1.ipynb"
    nb_b = OTHER / "20373681 CMP7005 PRAC1.ipynb"
    if nb_a.exists() and nb_b.exists():
        ma, mb = notebook_markdown(nb_a), notebook_markdown(nb_b)
        sh_a, sh_b = shingles(ma, 12), shingles(mb, 12)
        overlap = len(sh_a & sh_b)
        union = len(sh_a | sh_b) or 1
        lines.append(
            f"## Notebook markdown 12-word phrase overlap: **{100 * overlap / union:.1f}%** "
            f"({overlap} shared / {union} total phrases)"
        )
        lines.append(f"## Notebook markdown sequence similarity: **{difflib.SequenceMatcher(None, ma, mb).ratio() * 100:.1f}%**")
        dup_lines = longest_shared_line_block(ma, mb)
        lines.append("")
        lines.append("### Identical long lines in markdown (excluding URLs)")
        if dup_lines:
            for item in dup_lines:
                lines.append(f"- `{item}…`" if len(item) == 120 else f"- `{item}`")
        else:
            lines.append("- *(none ≥ 60 characters)*")

    lines.extend(
        [
            "",
            "## Architecture differences (manual)",
            "- **20371830:** `io_utils` / `transforms` / `stats_helpers`, matplotlib Streamlit, age groups Under 45–75+.",
            "- **20373681:** `clinic_data.prepare()`, Plotly Streamlit, age bands 18-39–70+.",
            "",
            "## Before you submit",
            "1. Delete the old `YOUR_ID CMP7005 PRAC1` copy if it still exists on disk.",
            "2. Only submit **this** folder (`20371830 CMP7005 PRAC1`).",
            "3. Record PRES1 in your own voice.",
        ]
    )
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(OUT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()