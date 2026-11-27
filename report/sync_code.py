r"""Copy the grammar and samples into report/code/ and regenerate real parser output.

The report never contains hand-typed code or hand-typed parser output: everything in
report/code/ is copied from the real files or produced by running the real parser.
Run this whenever the grammar, samples or tests change, then re-upload report/ to Overleaf.

    ..\.venv\Scripts\python.exe sync_code.py      (from the report folder)
"""
import shutil
import sys
from pathlib import Path

REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parent
PARSER_DIR = ROOT / "parser"
CODE = REPORT / "code"

sys.path.insert(0, str(PARSER_DIR))
from lark.exceptions import UnexpectedInput  # noqa: E402

from parser import format_error, parse, summarize  # noqa: E402

COPIES = {
    PARSER_DIR / "grammar" / "buildflow.bnf": "buildflow.bnf",
    ROOT / "docs" / "samples" / "demo.bflow": "demo.bflow",
    ROOT / "docs" / "samples" / "Makefile": "Makefile",
    ROOT / "docs" / "samples" / "CMakeLists.txt": "CMakeLists.txt",
    ROOT / "docs" / "samples" / "ci.sh": "ci.sh",
    PARSER_DIR / "tests" / "valid" / "04_layout_freedom.bflow": "layout_freedom.bflow",
}

# Parser runs whose real output is quoted in the report: (test file, output file name)
RUNS = [
    ("tests/valid/01_demo.bflow", "out_demo.txt"),
    ("tests/invalid/01_missing_semicolon.bflow", "out_missing_semicolon.txt"),
    ("tests/invalid/02_list_required.bflow", "out_list_required.txt"),
    ("tests/invalid/05_target_without_type.bflow", "out_target_without_type.txt"),
    ("tests/invalid/07_task_with_type.bflow", "out_task_with_type.txt"),
    ("tests/invalid/11_unterminated_string.bflow", "out_unterminated_string.txt"),
    ("tests/invalid/14_make_syntax.bflow", "out_make_syntax.txt"),
]


def run_parser(rel: str) -> str:
    text = (PARSER_DIR / rel).read_text(encoding="utf-8")
    try:
        tree = parse(text)
        return f"ACCEPTED  {rel}\n{summarize(tree)}\n"
    except UnexpectedInput as err:
        return f"REJECTED  {rel}\n{format_error(err, text, rel)}\n"


def test_table() -> tuple:
    """The PASS/FAIL table from the test suite (re-run now, not copied from an old run)."""
    lines = [f"{'RESULT':6}  {'EXPECTED':8}  {'GOT':8}  FILE"]
    passed = total = 0
    for kind, want in (("valid", True), ("invalid", False)):
        for p in sorted((PARSER_DIR / "tests" / kind).glob("*.bflow")):
            try:
                parse(p.read_text(encoding="utf-8"))
                got = True
            except UnexpectedInput:
                got = False
            total += 1
            passed += got == want
            lines.append(f"{'PASS' if got == want else 'FAIL':6}  {'accept' if want else 'reject':8}  "
                         f"{'accept' if got else 'reject':8}  {kind}/{p.name}")
    lines.append(f"\n{passed} passed, {total - passed} failed, {total} total")
    return "\n".join(lines) + "\n", passed, total


def bnf_rules_only() -> str:
    """The BNF exactly as laid out in grammar/buildflow.bnf (one alternative per line),
    with only the '#' comment lines removed. A blank line separates groups of rules.
    """
    out = []
    for line in (PARSER_DIR / "grammar" / "buildflow.bnf").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            if out and out[-1] != "":
                out.append("")
            continue
        out.append(line.rstrip())
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"


def main() -> int:
    CODE.mkdir(exist_ok=True)
    for src, name in COPIES.items():
        shutil.copyfile(src, CODE / name)
        print(f"copied    {name}")
    (CODE / "buildflow_rules.bnf").write_text(bnf_rules_only(), encoding="utf-8")
    print("generated buildflow_rules.bnf (comments removed, rules unchanged)")
    for rel, name in RUNS:
        (CODE / name).write_text(run_parser(rel), encoding="utf-8")
        print(f"generated {name}")
    table, passed, total = test_table()
    (CODE / "test_table.txt").write_text(table, encoding="utf-8")
    print(f"generated test_table.txt ({passed}/{total} passed)")
    make_zip()
    return 0 if passed == total else 1


def make_zip() -> None:
    """Bundle the report for Overleaf, with forward-slash paths (Overleaf runs on Linux)."""
    import zipfile
    items = [REPORT / n for n in ("main.tex", "preamble.tex", "titlepage.tex", "references.bib")]
    items += sorted((REPORT / "sections").rglob("*.tex")) + sorted(CODE.iterdir())
    target = ROOT / "report_overleaf.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for p in items:
            z.write(p, p.relative_to(REPORT).as_posix())
    print(f"built     {target.name} ({len(items)} files) for Overleaf upload")


if __name__ == "__main__":
    sys.exit(main())
