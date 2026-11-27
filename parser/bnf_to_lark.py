"""Mechanically translate grammar/buildflow.bnf (strict BNF) into grammar/buildflow.lark.

The BNF file is the single source of truth. This script only changes notation:
    <name-x>  ->  name_x        (Lark rule names cannot contain '-' or '<>')
    ::=       ->  :
    ε         ->  (empty alternative)
Terminals ("word"), token classes (IDENT, STRING, INTEGER) and the structure of
every production are copied unchanged. The lexical rules are appended at the end.

Usage:
    python bnf_to_lark.py            # write grammar/buildflow.lark
    python bnf_to_lark.py --check    # also build an LALR(1) parser and report conflicts
"""
import logging
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BNF_FILE = HERE / "grammar" / "buildflow.bnf"
LARK_FILE = HERE / "grammar" / "buildflow.lark"

LEXICAL_RULES = r'''
// ---------------------------------------------------------------- lexical rules
// (from the "lexical rules" section of buildflow.bnf)
IDENT: /[A-Za-z_][A-Za-z0-9_]*/
STRING: /"([^"\\\n]|\\.)*"/
INTEGER: /[0-9]+/
COMMENT: /\/\/[^\n]*/
%ignore COMMENT
%ignore /[ \t\r\n]+/
'''

TOKEN = re.compile(r'<[a-z0-9-]+>|"[^"]*"|ε|\||[A-Z]+')


def rule_name(nt: str) -> str:
    return nt.strip("<>").replace("-", "_")


def read_productions(text: str):
    """Return [(lhs, [alternative, ...])] where each alternative is a list of symbols."""
    productions, current = [], None
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()  # '#' starts a comment (never used inside terminals)
        if not line.strip():
            continue
        if "::=" in line:
            lhs, rhs = line.split("::=", 1)
            current = [lhs.strip(), rhs]
            productions.append(current)
        elif line.lstrip().startswith("|") and current is not None:
            current[1] += " " + line.strip()
        else:
            raise SyntaxError(f"Cannot read BNF line: {raw!r}")
    result = []
    for lhs, rhs in productions:
        alts, alt = [], []
        for tok in TOKEN.findall(rhs):
            if tok == "|":
                alts.append(alt)
                alt = []
            else:
                alt.append(tok)
        alts.append(alt)
        result.append((lhs, alts))
    return result


def to_lark(productions) -> str:
    out = ["// GENERATED from buildflow.bnf by bnf_to_lark.py. Do not edit by hand.", ""]
    for lhs, alts in productions:
        rendered = []
        for alt in alts:
            syms = []
            for s in alt:
                if s == "ε":
                    continue
                syms.append(rule_name(s) if s.startswith("<") else s)
            rendered.append(" ".join(syms))
        name = rule_name(lhs)
        pad = " " * (len(name) + 2)
        out.append(f"{name}: " + f"\n{pad}| ".join(rendered))
    out.append(LEXICAL_RULES)
    return "\n".join(out)


def check(grammar_text: str) -> int:
    """Build an LALR(1) parser and report any shift/reduce or reduce/reduce conflict."""
    from lark import Lark, logger
    from lark.exceptions import GrammarError

    messages = []

    class Collect(logging.Handler):
        def emit(self, record):
            messages.append(record.getMessage())

    handler = Collect()
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    try:
        Lark(grammar_text, parser="lalr", lexer="basic", start="program", debug=True)
    except GrammarError as e:
        print("CONFLICT (grammar rejected by LALR builder):\n", e)
        return 1
    finally:
        logger.removeHandler(handler)
    conflicts = [m for m in messages if "conflict" in m.lower() or "collision" in m.lower()]
    if conflicts:
        print("CONFLICTS FOUND:")
        for m in conflicts:
            print("  ", m)
        return 1
    print("LALR(1) table built: 0 shift/reduce, 0 reduce/reduce conflicts.")
    return 0


def main() -> int:
    productions = read_productions(BNF_FILE.read_text(encoding="utf-8"))
    lark_text = to_lark(productions)
    LARK_FILE.write_text(lark_text, encoding="utf-8")
    print(f"{len(productions)} BNF rules translated -> {LARK_FILE.name}")
    if "--check" in sys.argv:
        return check(lark_text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
