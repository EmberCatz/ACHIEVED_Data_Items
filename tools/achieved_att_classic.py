"""What AllTheThings' Classic data says about an item's past (2026-12-09, the user's ask: why a mount or companion
has no source).

    .venv\\Scripts\\python -I achieved_att_classic.py [--att <full checkout>]

Reads ATT's Classic Era source files (.contrib/.db/standard/ in a full checkout, out/att/full: kept out of git like
all of out/; the daily watch updates it) and keeps three facts per item, nothing else (no names, no text):
- "nyi": the item sits in a "NYI ..." file (ATT's lists of things never put into the game);
- "removed": the patch its own node's timeline removes it in ("1.4.0" from REMOVED_1_4_0), when no later line adds
  it back;
- "added": the patch it came with when that is after Classic ("2.0.1" from ADDED_2_0_1; major version 2 or more).

Writes data/att_classic.json: {"commit", "license", "nyi": [items], "removed": {item: "1.4.0"}, "added": {item:
"2.0.1"}}. Plain text parsing: comments are stripped first, so an item ATT commented out counts nowhere. MIT,
(c) AllTheThings WoW Addon; the notice ships with anything built from it (ATT-LICENSE.txt).
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ATT = HERE / "out" / "att" / "full"
OUT = HERE / "data" / "att_classic.json"

BLOCK_COMMENT = re.compile(r"--\[(=*)\[.*?\]\1\]", re.S)
LINE_COMMENT = re.compile(r"--[^\n]*")
STRING = re.compile(r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|\[(=*)\[.*?\]\1\]', re.S)
ITEM = re.compile(r"\bi\((\d+)\b")
TIMELINE = re.compile(r"\btimeline\s*=\s*\{([^{}]*)\}")
STEP = re.compile(r"\b(ADDED|REMOVED)_(\d+)_(\d+)_(\d+)\b")


def clean(code: str) -> str:
    """the code without comments; strings blanked to the same length (a "--" or bracket inside one can't mislead)"""
    code = STRING.sub(lambda m: '"' + " " * (len(m.group(0)) - 2) + '"' if not m.group(0).startswith("[") else
                      " " * len(m.group(0)), code)
    code = BLOCK_COMMENT.sub(lambda m: " " * len(m.group(0)), code)
    return LINE_COMMENT.sub(lambda m: " " * len(m.group(0)), code)


def own_node(code: str, start: int) -> str:
    """the text of the call starting at `start` ("i(123, { ... })"), by matching brackets"""
    depth, i = 0, code.index("(", start)
    for j in range(i, min(len(code), i + 20000)):
        c = code[j]
        if c in "({":
            depth += 1
        elif c in ")}":
            depth -= 1
            if depth == 0:
                return code[start:j + 1]
    return code[start:start + 200]


def own_timeline(node: str) -> list:
    """the timeline of the node itself (not of an item nested in it): the first timeline before any nested i( / n("""
    head = re.split(r"\b[inq]\(\d", node[2:], maxsplit=1)[0]
    m = TIMELINE.search(head)
    return STEP.findall(m.group(1)) if m else []


def read(att: pathlib.Path, commit: str) -> dict:
    root = att / ".contrib" / ".db" / "standard"
    nyi, removed, added = set(), {}, {}
    for path in sorted(root.rglob("*.lua")):
        code = clean(path.read_text(encoding="utf-8", errors="replace"))
        never = path.name.upper().startswith("NYI ")
        for m in ITEM.finditer(code):
            item = int(m.group(1))
            if never:
                nyi.add(item)
                continue
            steps = own_timeline(own_node(code, m.start()))
            if not steps:
                continue
            kind, a, b, c = steps[-1]  # (the last step is where the item stands now)
            patch = f"{a}.{b}.{c}"
            if kind == "REMOVED":
                removed.setdefault(item, patch)
            elif steps[0][0] == "ADDED" and int(steps[0][1]) >= 2:
                first = steps[0]
                added.setdefault(item, f"{first[1]}.{first[2]}.{first[3]}")
    # an item listed as never implemented in one file and sold somewhere else: the NYI list is the stronger claim only
    # when nothing else lists it, so keep both facts and let the build decide (it uses nyi only without a source)
    return {"commit": commit, "license": "MIT, (c) AllTheThings WoW Addon, https://github.com/ATTWoWAddon/AllTheThings",
            "nyi": sorted(nyi), "removed": {str(k): v for k, v in sorted(removed.items())},
            "added": {str(k): v for k, v in sorted(added.items())}}


def head_of(att: pathlib.Path) -> str:
    import subprocess
    return subprocess.run(["git", "-C", str(att), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() or "?"


def main() -> None:
    args = sys.argv[1:]
    att = pathlib.Path(args[args.index("--att") + 1]) if "--att" in args else ATT
    if not (att / ".contrib" / ".db" / "standard").exists():
        sys.exit(__doc__ + "\nNo full checkout: git clone --depth 1 https://github.com/ATTWoWAddon/AllTheThings.git out/att/full")
    out = read(att, head_of(att))
    OUT.write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"ATT Classic {out['commit'][:10]}: {len(out['nyi']):,} never implemented, {len(out['removed']):,} removed, "
          f"{len(out['added']):,} added after Classic: {OUT}")


if __name__ == "__main__":
    main()
