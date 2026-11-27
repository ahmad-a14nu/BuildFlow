"""Run the BuildFlow parser test suite.

    tests/valid/*.bflow    must be ACCEPTED
    tests/invalid/*.bflow  must be REJECTED (first line says why: "// expect: REJECT - ...")

Prints a results table plus each rejection message, and writes the same text to
tests/results.txt so it can be quoted in the report as evidence.
Exit code 0 only if every test behaves as expected.
"""
import io
import sys
from contextlib import redirect_stdout
from pathlib import Path

from lark.exceptions import UnexpectedInput

from parser import format_error, parse

HERE = Path(__file__).resolve().parent
TESTS = HERE / "tests"


def run() -> int:
    passed = failed = 0
    details = []
    print(f"{'RESULT':6}  {'EXPECTED':8}  {'GOT':8}  FILE")
    for kind, want_accept in (("valid", True), ("invalid", False)):
        for path in sorted((TESTS / kind).glob("*.bflow")):
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(HERE).as_posix()
            try:
                parse(text)
                accepted, msg = True, ""
            except UnexpectedInput as err:
                accepted, msg = False, format_error(err, text, rel)
            ok = accepted == want_accept
            passed += ok
            failed += not ok
            print(f"{'PASS' if ok else 'FAIL':6}  {'accept' if want_accept else 'reject':8}  "
                  f"{'accept' if accepted else 'reject':8}  {rel}")
            if not accepted:
                why = text.split("\n", 1)[0].replace("// expect:", "").strip()
                details.append(f"{why}\n{msg}")
    print(f"\n{passed} passed, {failed} failed, {passed + failed} total\n")
    print("Rejection messages")
    print("------------------")
    for d in details:
        print(d + "\n")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = run()
    out = buf.getvalue()
    print(out, end="")
    (TESTS / "results.txt").write_text(out, encoding="utf-8")
    sys.exit(code)
