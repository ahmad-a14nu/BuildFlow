"""BuildFlow interactive mode: type BuildFlow by hand and have it checked immediately.

    python repl.py

How input is checked
  * Type a declaration (target, task, profile, workflow, guard). It may span several lines;
    the prompt changes to '...' until every '{' is closed, then the input is checked.
  * Declarations are checked on their own: an invisible 'project' header is added for you,
    so you do not have to type one each time. Line numbers in errors match what you typed.
  * If your input starts with 'project', it is checked exactly as typed (a whole program).
  * Press Enter on an empty '...' line to check incomplete input anyway (e.g. a missing '}').

Commands
  :help        show this help
  :tree        toggle printing the parse tree for accepted input
  :file PATH   check a .bflow file
  :example     show an example you can copy
  :quit        exit (Ctrl+Z then Enter on Windows, Ctrl+D on Linux/macOS also works)
"""
import sys
from pathlib import Path

from lark.exceptions import UnexpectedInput

from parser import format_error, get_parser, parse, summarize

HIDDEN_HEADER = "project interactive { }\n"   # one hidden line, see line_offset below
EXAMPLE = '''target core : library { sources ["core.cpp"]; }

target app : executable {
    sources ["main.cpp"];
    depends [core];
}

task tests { after [app]; run "./app --test"; retry 2; }

Try breaking it:   task tests { retry "two"; }'''


def scan(text: str):
    """Return (unclosed '{' count, whether some line has an unterminated string).

    Braces inside strings and // comments are ignored. Strings cannot span lines in
    BuildFlow, so an unterminated string is already a certain error.
    """
    depth, in_str, broken, i = 0, False, False, 0
    while i < len(text):
        c = text[i]
        if in_str:
            if c == "\\":
                i += 1
            elif c == '"':
                in_str = False
            elif c == "\n":
                in_str, broken = False, True
        elif c == '"':
            in_str = True
        elif text.startswith("//", i):
            nl = text.find("\n", i)
            i = len(text) if nl == -1 else nl
            continue
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        i += 1
    return depth, broken or in_str


def check(user_text: str, show_tree: bool) -> None:
    """Parse the user's text and print ACCEPTED (+ summary) or the syntax error."""
    whole_program = user_text.lstrip().startswith("project")
    text = user_text if whole_program else HIDDEN_HEADER + user_text
    offset = 0 if whole_program else 1
    try:
        tree = parse(text)
    except UnexpectedInput as err:
        print("REJECTED")
        print(format_error(err, text, "input", line_offset=offset))
        return
    print("ACCEPTED")
    summary = summarize(tree, line_offset=offset, skip_hidden=not whole_program)
    print(summary if summary else "  (no declarations)")
    if show_tree:
        print(tree.pretty())


def read_entry(first_prompt: str = "bflow> ", more_prompt: str = "  ...> "):
    """Read one entry: a ':' command, or BuildFlow text with all braces closed."""
    lines = []
    while True:
        try:
            line = input(first_prompt if not lines else more_prompt)
        except EOFError:
            return None if not lines else "\n".join(lines)
        if not lines:
            if not line.strip():
                continue                       # ignore empty lines between entries
            if line.strip().startswith(":"):
                return line.strip()
        elif not line.strip():
            return "\n".join(lines)            # empty line = check what we have
        lines.append(line)
        text = "\n".join(lines)
        depth, broken_string = scan(text)
        if broken_string or (depth <= 0 and "}" in text):
            return text


def main() -> int:
    get_parser()  # build the LALR(1) tables once, before the first prompt
    interactive = sys.stdin.isatty()
    if interactive:
        print("BuildFlow interactive mode. Grammar: grammar/buildflow.bnf (LALR(1)).")
        print("Type a declaration and close its braces to check it. :help for help, :quit to exit.\n")
    show_tree = False
    while True:
        entry = read_entry() if interactive else read_entry("", "")
        if entry is None or entry in (":quit", ":q", ":exit"):
            if interactive:
                print("bye")
            return 0
        if not interactive:
            print(f"bflow> {entry}")
        if entry in (":help", ":h"):
            print(__doc__)
        elif entry == ":tree":
            show_tree = not show_tree
            print(f"parse tree printing {'ON' if show_tree else 'OFF'}")
        elif entry == ":example":
            print(EXAMPLE)
        elif entry.startswith(":file"):
            path = Path(entry[len(":file"):].strip().strip('"'))
            if not path.is_file():
                print(f"file not found: {path}")
            else:
                text = path.read_text(encoding="utf-8")
                try:
                    tree = parse(text)
                    print(f"ACCEPTED  {path}\n{summarize(tree)}")
                except UnexpectedInput as err:
                    print(f"REJECTED  {path}\n{format_error(err, text, str(path))}")
        elif entry.startswith(":"):
            print(f"unknown command {entry}; type :help")
        else:
            check(entry, show_tree)
        print()


if __name__ == "__main__":
    sys.exit(main())
