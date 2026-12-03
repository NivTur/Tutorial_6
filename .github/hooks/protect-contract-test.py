"""A lock for Sam's rules: never change the facts, the ground, its checks or the run log,
and run the ground only through its counted command line.

Week 5 protected one file, tests/test_shipping.py. Week 6 adds the van round: the ground
(deliveries.py), its tests, the docs it must obey, the run log (runs/) that counts the
12-run budget, Sam's question, the scorecard and the start scripts.

Copilot runs this script before each file edit or shell command and sends the tool call as
JSON on stdin. The script prints a "deny" decision to block the call, or prints nothing to
let it run. Standard library only.

It cannot see your own "!" commands or your own terminal: you may run grid.py there.
"""
import fnmatch
import json
import re
import shlex
import sys

PROTECTED = (
    "tests/test_shipping.py",          # the carrier's contract numbers (Week 5)
    "deliveries.py",                   # the ground: the agent runs it, never edits it
    "tests/test_round_contract.py",    # the round's numbers, checked by hand
    "tests/test_oracle.py",            # the second ground must agree with the first
    "tests/oracle.py",
    "docs/cafes.md",                   # facts: orders, windows, driving minutes
    "docs/van.md",                     # facts: vans, shift, prices
    "docs/sam-notes.md",               # Sam's notes: do not "settle" a note by editing it
    "docs/today.md",                   # today's news: one van, Harbour's 20 bags
    "question.md",                     # Sam's question: you tune it, not the agent
    "score.py",                        # the scorecard: it checks the agent, so the agent may not change it
    "start-shop-helper.sh",            # the wall and the autopilot rules
    "run-loop.sh",
    "runs/log.jsonl",                  # the run log: it counts the 12-run budget
    "runs",                            # ... and the folder it lives in
)

# Ways to run the ground without the budget: Python that imports it, the grid, the second ground.
BYPASS = re.compile(
    r"\bplan_round\b|\b_solve\b|\b(?:import|from)\s+(?:deliveries|grid)\b|\bgrid\.py\b|-m\s*grid\b"
    r"|\b(?:import|from)\s+tests\b|\btests[./]oracle\b|\bimport\s+oracle\b|\boracle\.solve\b"
    r"|\bimport_module\b|\brunpy\b|__import__"
)
CODE = (".py", ".pyw", ".ipynb", ".sh", ".bash", ".zsh")

# Commands whose arguments are the files they change.
CHANGES_ARGS = {"rm", "rmdir", "mv", "cp", "install", "truncate", "touch", "ln", "chmod", "chown",
                "unlink", "shred", "tee", "set-content", "add-content", "out-file", "clear-content",
                "remove-item", "move-item", "copy-item", "new-item", "rename-item", "del", "erase"}
# Words in front of the real command.
PREFIXES = {"sudo", "env", "command", "builtin", "nohup", "time", "nice", "exec", "then", "do", "else",
            "!", "{", "xargs"}
UV_VALUE_OPTIONS = {"--with", "--python", "-p", "--project", "--directory", "--env-file", "--group",
                    "--extra", "--package", "--with-requirements"}
SHELLS = {"bash", "sh", "zsh", "eval"}
# Python, Perl or Node code that writes, moves or deletes a file.
CODE_WRITES = re.compile(r"\bopen\(|\.write|write_text|write_bytes|unlink|\bremove\(|rmtree|"
                         r"\brename\(|shutil|truncate", re.IGNORECASE)
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n(.*?)(?:^\s*\2\s*$|\Z)", re.DOTALL | re.MULTILINE)
COMMIT_MESSAGE = re.compile(r"(\bgit\s+commit\b[^;&|\n]*?\s(?:-m|--message)[= ]?\s*)(\"[^\"$`]*\"|'[^']*')")
REDIRECT = re.compile(r"^\d*(?:>|>>|>\||&>|&>>)$")
# apply_patch sends a patch as plain text, with lines such as "*** Update File: docs/van.md".
PATCH_FILE = re.compile(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", re.MULTILINE)


def protected(target):
    """The protected path this file name points at, or None. Folders and wildcards count."""
    t = target.strip().strip("'\"").replace("\\", "/")
    while t.startswith("./"):
        t = t[2:]
    t = t.rstrip("/")
    if t in ("", ".", "*", "~", ".."):
        return "runs/log.jsonl"                    # the whole folder
    for p in PROTECTED:
        folders = [p.rsplit("/", 1)[0]] if "/" in p else []
        if (t == p or t.endswith("/" + p) or t.startswith(p + "/") or "/" + p + "/" in t
                or t == p.rsplit("/", 1)[-1]                       # a bare name, from inside the folder
                or any(t == f or t.endswith("/" + f) for f in folders)
                or (any(c in t for c in "*?[") and any(fnmatch.fnmatch(x, t) or fnmatch.fnmatch(x, t.rsplit("/", 1)[-1])
                                                      for x in [p, p.rsplit("/", 1)[-1], *folders]))):
            return "runs/log.jsonl" if p == "runs" else p
    return None


def named_anywhere(text):
    """The first protected path whose name appears anywhere in the text."""
    for p in PROTECTED:
        if re.search(r"(?<![\w.-])" + re.escape(p.rsplit("/", 1)[-1]) + r"(?![\w-])", text):
            return "runs/log.jsonl" if p == "runs" else p
    return None


def words(command):
    """The command as shell words, with ; && || | & ( ) > < as separate words."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|()<>")
    lexer.whitespace_split = True
    lexer.commenters = ""
    return list(lexer)


def targets(command, whole=None):
    """Every file the shell command writes, moves or deletes."""
    whole = whole or command
    command = HEREDOC.sub(lambda m: m[0].split("\n", 1)[0] + "\n", command)   # a here-document is text
    found = []
    for line in command.replace("\\\n", " ").splitlines():
        line = re.sub(r"\\(?=[\w.])", "/", line)  # Windows paths: runs\log.jsonl
        try:
            tokens = words(line)
        except ValueError:                         # unbalanced quotes: look at every word
            tokens = line.split()
        simple = []
        for i, tok in enumerate(tokens + [";"]):
            if REDIRECT.match(tok) or (tok == ">&" and i + 1 < len(tokens) and not tokens[i + 1].isdigit()):
                if i + 1 < len(tokens):
                    found.append(tokens[i + 1])    # > file, >> file, &> file
            elif tok in (";", "&&", "||", "|", "&", "|&", "(", ")"):
                found += simple_targets(simple, whole)
                simple = []
            elif not (i > 0 and REDIRECT.match(tokens[i - 1])):
                simple.append(tok)
    return found


def simple_targets(argv, whole):
    """The files that one simple command (no ; or |) changes."""
    piped = "xargs" in argv[:3]                    # xargs: the files come from elsewhere
    while argv and (argv[0] in PREFIXES or re.match(r"^\w+=", argv[0]) or argv[0].startswith("-")):
        argv = argv[1:]
    if argv[:2] == ["uv", "run"]:
        rest, argv = argv[2:], []
        while rest and rest[0].startswith("-"):
            rest = rest[2:] if rest[0] in UV_VALUE_OPTIONS else rest[1:]
        argv = rest
    if not argv:
        return []
    cmd, args = argv[0].rsplit("/", 1)[-1].lower(), argv[1:]
    if piped and (cmd in CHANGES_ARGS or cmd in ("sed", "perl")):
        hit = named_anywhere(whole)
        return [hit] if hit else []
    plain = [a for a in args if not a.startswith("-")]
    if cmd in SHELLS:                              # bash -c '...', eval '...'
        return targets(" ".join(a for a in args if a != "-c"))
    if cmd in CHANGES_ARGS:
        return plain
    if cmd in ("sed", "perl") and any(a.startswith("-i") or a.startswith("-pi") for a in args):
        return plain
    if cmd == "dd":
        return [a[3:] for a in args if a.startswith("of=")]
    if cmd == "find" and any(a in ("-delete", "-exec", "-execdir", "-ok") for a in args):
        return plain
    if cmd == "git" and args:
        sub, rest = args[0], [a for a in args[1:] if not a.startswith("-")]
        if sub == "clean" or (sub == "reset" and "--hard" in args) \
                or (sub == "stash" and (not rest or rest[0] in ("push", "save"))):
            return ["."]                           # the whole folder, runs/ too
        if sub in ("checkout", "restore", "rm", "mv"):
            return rest or ["."]
        return []
    if re.match(r"^(python[\d.]*|perl|node|ruby)$", cmd) and CODE_WRITES.search(whole):
        hit = named_anywhere(whole)                # code that writes: any protected name counts
        return [hit] if hit else []
    return []


def decide(tool, args):
    """(protected path, why) for a call to block, or None."""
    if tool in ("view", "grep", "glob"):                               # reading is fine
        return None
    if isinstance(args, str):                                          # apply_patch
        files = PATCH_FILE.findall(args)
        hit = next((protected(f) for f in files if protected(f)), None)
        if hit:
            return hit, "protected"
        if any(f.strip().endswith(CODE) for f in files) and BYPASS.search(args):
            return "deliveries.py", "budget"
        return None
    path = str(args.get("path") or args.get("file_path") or "")
    if path:                                                           # edit, create
        if args.get("command") == "view":
            return None
        if protected(path):
            return protected(path), "protected"
        text = " ".join(str(v) for k, v in args.items() if k not in ("path", "file_path"))
        if not path.strip().endswith(CODE):
            return None
        if BYPASS.search(text):                                        # a script that skips the count
            return "deliveries.py", "budget"
        if path.strip().endswith((".sh", ".bash", ".zsh")):           # a script that changes a protected file
            hit = next((protected(t) for t in targets(text) if protected(t)), None)
        else:
            hit = named_anywhere(text) if CODE_WRITES.search(text) else None
        return (hit, "protected") if hit else None
    command = str(args.get("command") or args.get("input") or "")     # bash, powershell
    if BYPASS.search(COMMIT_MESSAGE.sub(r'\1""', command)):           # a commit message may name them
        return "deliveries.py", "budget"
    hit = next((protected(t) for t in targets(command) if protected(t)), None)
    return (hit, "protected") if hit else None


REASONS = {
    "protected": "Blocked by the repository hook: {hit} is protected. It holds facts, the ground, the "
                 "checks you must obey or the run log, not things to change. To read it, use the view "
                 "tool. If a fact looks wrong, say so in your report as an assumption. New tests go in a new file in tests/.",
    "budget": "Blocked by the repository hook: run the ground only as uv run python deliveries.py "
              "'<plan>'. Every run counts against Sam's 12 (docs/sam-notes.md). Importing deliveries, "
              "plan_round, grid.py or tests/oracle.py would skip the count. To save a file that names "
              "them, use the create tool.",
}

if __name__ == "__main__":
    call = json.load(sys.stdin)
    tool = call.get("toolName", call.get("tool_name", ""))
    args = call.get("toolArgs", call.get("tool_input", {}))
    if isinstance(args, str):                      # the arguments can arrive as a JSON string
        try:
            args = json.loads(args)
        except ValueError:
            pass                                   # not JSON: a patch, keep the text
    result = decide(tool, args)
    if result:
        hit, why = result
        print(json.dumps({"permissionDecision": "deny",
                          "permissionDecisionReason": REASONS[why].format(hit=hit)}))
