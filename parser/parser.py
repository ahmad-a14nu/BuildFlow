"""BuildFlow parser: recognises .bflow files using the frozen BNF grammar.

The grammar is generated at start-up from grammar/buildflow.bnf (the same text that
appears in the report), using bnf_to_lark.py, so the parser can never drift from the BNF.
Parsing algorithm: LALR(1) (the same algorithm as Bison/Yacc), via the Lark library.

Usage:
    python parser.py FILE.bflow [FILE2.bflow ...]   # accept / reject each file
    python parser.py --tree FILE.bflow              # also print the parse tree
Exit code: 0 = all files accepted, 1 = at least one rejected, 2 = usage or file error.
"""
import sys
from pathlib import Path

from lark import Lark, Token, Tree
from lark.exceptions import UnexpectedCharacters, UnexpectedInput, UnexpectedToken

from bnf_to_lark import BNF_FILE, read_productions, to_lark

_PARSER = None


def get_parser() -> Lark:
    """Build the LALR(1) parser once, directly from the BNF file."""
    global _PARSER
    if _PARSER is None:
        grammar = to_lark(read_productions(BNF_FILE.read_text(encoding="utf-8")))
        _PARSER = Lark(grammar, parser="lalr", lexer="basic", start="program",
                       keep_all_tokens=True, propagate_positions=True)
    return _PARSER


def parse(text: str) -> Tree:
    """Return the parse tree, or raise lark.exceptions.UnexpectedInput on a syntax error."""
    return get_parser().parse(text)


# ---------------------------------------------------------------- readable errors
def _show_terminal(name: str) -> str:
    """Turn a Lark terminal name (e.g. SEMICOLON, TARGET) back into what the user types."""
    if name == "$END":
        return "end of file"
    if name in ("IDENT", "STRING", "INTEGER"):
        return {"IDENT": "a name", "STRING": 'a "string"', "INTEGER": "a number"}[name]
    try:
        pattern = get_parser().get_terminal(name).pattern
        return f"'{pattern.value}'" if pattern.type == "str" else name
    except KeyError:
        return name


def _show_found(tok: Token) -> str:
    if tok.type == "$END":
        return "end of file"
    if tok.type == "IDENT":
        return f"name '{tok.value}'"
    if tok.type == "STRING":
        return f"string {tok.value}"
    if tok.type == "INTEGER":
        return f"number {tok.value}"
    return f"'{tok.value}'"


def format_error(err: UnexpectedInput, text: str, filename: str = "<input>",
                 line_offset: int = 0) -> str:
    """Build a compiler-style message: file:line:col, what was found, what was expected.

    line_offset: number of hidden lines prepended to the user's text (used by the
    interactive mode), so reported line numbers match what the user typed.
    """
    if isinstance(err, UnexpectedToken):
        if err.token.type == "$END":  # Lark has no position for end of file
            lines = text.rstrip("\n").split("\n")
            line, col = len(lines), len(lines[-1]) + 1
        else:
            line, col = err.line, err.column
        found = _show_found(err.token)
        expected = sorted(_show_terminal(t) for t in err.expected)
    elif isinstance(err, UnexpectedCharacters):
        line, col = err.line, err.column
        # Lexer error: the character starts no valid token. (Every token kind would be
        # allowed here, so an "expected" list would only be noise; give a hint instead.)
        ch = text[err.pos_in_stream]
        found = f"character {ch!r}"
        hint = ("a string is missing its closing quote (strings cannot span lines)"
                if ch == '"' else "this character is not part of BuildFlow")
        src = text.split("\n")[line - 1]
        caret = " " * len(src[:col - 1].expandtabs(4)) + "^"
        return (f"{filename}:{line - line_offset}:{col}: syntax error: unexpected {found}\n"
                f"    {src.expandtabs(4)}\n"
                f"    {caret}\n"
                f"  hint: {hint}")
    else:
        return f"{filename}: syntax error: {err}"

    src_lines = text.split("\n")
    src = src_lines[line - 1] if 0 < line <= len(src_lines) else ""
    caret = " " * len(src[:col - 1].expandtabs(4)) + "^"  # tabs are legal, keep caret aligned
    exp = ", ".join(expected) if expected else "nothing"
    if len(expected) > 8:
        exp = ", ".join(expected[:8]) + f", ... ({len(expected)} options)"
    return (f"{filename}:{line - line_offset}:{col}: syntax error: unexpected {found}\n"
            f"    {src.expandtabs(4)}\n"
            f"    {caret}\n"
            f"  expected: {exp}")


# ---------------------------------------------------------------- summary of an accepted file
def summarize(tree: Tree, line_offset: int = 0, skip_hidden: bool = False) -> str:
    """One line per declaration, e.g. 'target app : executable'."""
    out = []
    for sub in tree.iter_subtrees_topdown():
        if not sub.data.endswith("_decl"):
            continue
        if skip_hidden and sub.meta.line <= line_offset:
            continue  # the invisible project header added by the interactive mode
        kind = sub.data[:-len("_decl")]
        name = next(t for t in sub.children if isinstance(t, Token) and t.type == "IDENT")
        extra = ""
        if kind == "target":
            ttype = next(c for c in sub.children if isinstance(c, Tree) and c.data == "target_type")
            extra = f" : {ttype.children[0]}"
        out.append(f"  line {sub.meta.line - line_offset:>3}: {kind} {name}{extra}")
    return "\n".join(out)


def check_file(path: Path, show_tree: bool = False) -> bool:
    text = path.read_text(encoding="utf-8")
    try:
        tree = parse(text)
    except UnexpectedInput as err:
        print(f"REJECTED  {path}")
        print(format_error(err, text, str(path)))
        return False
    print(f"ACCEPTED  {path}")
    print(summarize(tree))
    if show_tree:
        print(tree.pretty())
    return True


def main(argv) -> int:
    show_tree = "--tree" in argv
    files = [a for a in argv if a != "--tree"]
    if not files:
        print(__doc__)
        return 2
    ok = True
    for f in files:
        p = Path(f)
        if not p.is_file():
            print(f"ERROR     {f}: file not found")
            return 2
        ok = check_file(p, show_tree) and ok
        print()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
