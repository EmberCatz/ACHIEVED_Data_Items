"""Hand-written "How to get it" notes for companions, mounts and toys (2026-12-09, clean-room; ACHIEVED/docs/PLAN.md
section 3, "Words, not just data").

    .venv\\Scripts\\python -I achieved_howto.py candidates [--all]   which items need a note, with the facts for each
    .venv\\Scripts\\python -I achieved_howto.py check                 every note's facts exist, its names match them

The notes themselves live in data/howto_notes.json, written by hand from the facts this script prints:
    {"<item id>": {"en": "...", "de": "...", "facts": ["quest:7946", "npc:14828", "item:12345", ...]}}
Fact kinds: quest, npc, item, object, faction, event (the event domain's key, e.g. "event:winterveil"), spell, zone (a
uiMap: UiMap.csv), map (an instance: Map.csv, Data_Loot's dungeons).
achieved_build_items.py reads them into Data_Items' `howto` domain through `load_notes`, which refuses a note without
facts or with a fact our data doesn't have.

Sources (guard 3 of docs/PROMPT-howto-notes.md, nothing else): the three data addons' Data.lua, data/att_forever.json,
data/att_classic.json, data/fdb_forever.json, the classic-db dump (out/classicdb/) and the client's tables in
out/wago/<newest 1.60.1 build>/. Only ids and names are taken from them, never a sentence.
"""
import csv
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
NOTES = HERE / "data" / "howto_notes.json"
WAGO = HERE / "out" / "wago"
KINDS = ("quest", "npc", "item", "object", "faction", "event", "spell", "zone", "map")
FACT = re.compile(r"^(" + "|".join(KINDS) + r"):([A-Za-z0-9_]+)$")


def newest_build() -> pathlib.Path:
    """the newest Forever client folder with tables (1.60.1.99999 is an empty test folder)"""
    builds = [p for p in WAGO.glob("1.60.1.*") if (p / "Toy.csv").exists()]
    return max(builds, key=lambda p: tuple(int(x) for x in p.name.split(".")))


def read_csv(name: str) -> list:
    with open(newest_build() / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_addon(name: str) -> dict:
    sys.path.insert(0, str(HERE))
    from achieved_data_diff import load
    return load(ROOT / name)


def records(dom: dict) -> dict:
    """{id: {field: value}} with every field as text"""
    names, out = dom["fields"], {}
    for k, raw in dom["records"].items():
        parts = raw.split("|")
        parts += [""] * (len(names) - len(parts))
        out[k] = dict(zip(names, parts))
    return out


def ids(text: str) -> list:
    return [int(x) for x in re.findall(r"\d+", text or "")]


def unpack(text: str) -> list:
    """an IdSet body ("gap.run,...", base 36) -> ids"""
    out, prev = [], 0
    for token in filter(None, (text or "").split(",")):
        gap, _, run = token.partition(".")
        first = prev + int(gap, 36)
        last = first + (int(run, 36) if run else 0)
        out += range(first, last + 1)
        prev = last
    return out


def unpack_counts(text: str) -> dict:
    out, prev = {}, 0
    for token in filter(None, (text or "").split(",")):
        gap, _, n = token.partition("=")
        prev += int(gap, 36)
        out[prev] = int(n, 36)
    return out


# -- what our data knows: kind -> {id: {names}} ---------------------------------------------------------------------

def known_facts(dump: dict | None = None) -> dict:
    """Every id our data has, with the names it gives each (several sources may spell one differently). dump: the
    classic-db tables the items build already read (achieved_build_items.read_dump); without it the dump is read here."""
    facts = {k: {} for k in KINDS}

    def add(kind, i, name=""):
        s = facts[kind].setdefault(str(i), set())
        if name:
            s.add(str(name))
    items = load_addon("ACHIEVED_Data_Items")
    quests = load_addon("ACHIEVED_Data_Quests")
    for i, r in records(items["gear"]).items():
        add("item", i, r.get("name"))
    for i in items["itemsrc"]["records"]:
        add("item", i)
    for i, r in records(items["npcpos"]).items():
        add("npc", i, r.get("name"))
    for i, r in records(items["event"]).items():
        add("event", r["key"])
    for i, r in records(items["collect"]).items():
        add("spell", i)
    for i, r in records(quests["quest"]).items():
        add("quest", i, r.get("name"))
    for i, r in records(quests["qnpc"]).items():
        add("npc", i, r.get("name"))
    for i, r in records(quests["qobject"]).items():
        add("object", i, r.get("name"))
    for row in read_csv("ItemSparse.csv"):
        add("item", int(row["ID"]), row["Display_lang"])
    for row in read_csv("Faction.csv"):
        add("faction", int(row["ID"]), row["Name_lang"])
    for row in read_csv("GameObjects.csv"):
        add("object", int(row["ID"]), row.get("Name_lang", ""))
    for row in read_csv("Creature.csv"):
        add("npc", int(row["ID"]), row.get("Name_lang", ""))
    for row in read_csv("QuestV2.csv"):
        add("quest", int(row["ID"]))
    for row in read_csv("UiMap.csv"):
        add("zone", int(row["ID"]), row["Name_lang"])
    for row in read_csv("Map.csv"):
        add("map", int(row["ID"]), row["MapName_lang"])
    for i, r in records(load_addon("ACHIEVED_Data_Loot")["dungeon"]).items():
        add("map", i, r.get("name"))
    for row in read_csv("SpellName.csv"):
        add("spell", int(row["ID"]), row.get("Name_lang", ""))
    att = json.loads((HERE / "data" / "att_forever.json").read_text(encoding="utf-8"))
    for i, name in att.get("names", {}).items():
        add("npc", i, name if isinstance(name, str) else (name[0] if name else ""))
    for i, q in att.get("quests", {}).items():
        add("quest", i, q.get("name", "") if isinstance(q, dict) else "")
    fdb = json.loads((HERE / "data" / "fdb_forever.json").read_text(encoding="utf-8"))
    for i, name in fdb.get("names", {}).items():
        add("npc", i, name if isinstance(name, str) else "")
    for i, q in fdb.get("quests", {}).items():
        add("quest", i, q.get("title", "") if isinstance(q, dict) else "")
    if dump is None:
        import achieved_build_items as b
        dump = b.read_dump(sorted((HERE / "out" / "classicdb").glob("ClassicDB_*.sql.gz"))[-1])
    import achieved_build_items as b
    for table, kind, key in (("item_template", "item", "entry"), ("creature_template", "npc", "Entry"),
                             ("quest_template", "quest", "entry"), ("gameobject_template", "object", "entry")):
        if table in dump:
            for r in b.rows_as_dicts(dump[table]):
                i = b.num(r.get(key) or r.get(key.lower()) or 0)
                if i:
                    add(kind, i, r.get("name") or r.get("Name") or r.get("Title") or "")
    return facts


def load_notes(path: pathlib.Path, facts: dict) -> dict:
    """{item id: (en, de)} from data/howto_notes.json; raises ValueError on a note without facts, with a fact of an
    unknown kind, or with an id our data doesn't have."""
    if not path.exists():
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))
    out, bad = {}, []
    for item, note in raw.items():
        if item.startswith("_"):  # (a comment key)
            continue
        if not str(item).isdigit():
            bad.append(f"{item}: the key must be an item id")
            continue
        en, de, fs = note.get("en", "").strip(), note.get("de", "").strip(), note.get("facts") or []
        if not en or not de:
            bad.append(f"{item}: needs both en and de")
        if not fs:
            bad.append(f"{item}: no facts")
        if f"item:{item}" not in fs:
            bad.append(f"{item}: its own item:{item} is not among its facts")
        for fact in fs:
            m = FACT.match(fact)
            if not m:
                bad.append(f"{item}: fact {fact!r} is not kind:id ({', '.join(KINDS)})")
            elif m.group(2) not in facts[m.group(1)]:
                bad.append(f"{item}: fact {fact} is not in our data")
        if "|" in en + de:
            bad.append(f"{item}: '|' would split the record")
        out[int(item)] = (en, de)
    if bad:
        raise ValueError("howto_notes.json refused:\n  " + "\n  ".join(bad))
    return out


# -- candidates ------------------------------------------------------------------------------------------------------

def candidates(show_all: bool = False) -> None:
    items = load_addon("ACHIEVED_Data_Items")
    qd = load_addon("ACHIEVED_Data_Quests")
    gear, src, coll = records(items["gear"]), records(items["itemsrc"]), records(items["collect"])
    recipe, npcs, events = records(items["recipe"]), records(items["npcpos"]), records(items["event"])
    quests, chains = records(qd["quest"]), records(qd["qchain"])
    names = {int(r["ID"]): r["Display_lang"] for r in read_csv("ItemSparse.csv")}
    factions = {int(r["ID"]): r["Name_lang"] for r in read_csv("Faction.csv")}
    qnpc = records(qd["qnpc"])

    def iname(i):
        return names.get(i) or (gear.get(i) or {}).get("name") or f"#{i}"

    def nname(i):
        return (npcs.get(i) or {}).get("name") or (qnpc.get(i) or {}).get("name") or f"#{i}"

    def qname(i):
        return (quests.get(i) or {}).get("name") or f"#{i}"

    def chain(q, seen=None):
        """the quests needed before q, deepest first (preSingle: any one, the first is followed; preGroup: all)"""
        seen = seen or set()
        if q in seen or q not in quests:
            return []
        seen.add(q)
        r = quests[q]
        before = []
        for p in ids(r.get("preGroup")) + ids(r.get("preSingle"))[:1]:
            before += chain(p, seen) + [p]
        # a quest whose nextQuest is q leads into it too
        return list(dict.fromkeys(before))
    leads = {}
    for q, r in quests.items():
        for n in ids(r.get("nextQuest")):
            leads.setdefault(n, []).append(q)
    in_chain = {}
    for c, r in chains.items():
        for q in ids(r.get("quests")):
            in_chain[q] = r.get("name")
    wanted = {}
    for spell, r in coll.items():
        if r.get("item", "").isdigit():
            wanted[int(r["item"])] = ("mount" if r["kind"] == "m" else "pet", spell, r)
    for row in read_csv("Toy.csv"):
        wanted.setdefault(int(row["ItemID"]), ("toy", None, None))
    # the Catalogue's other companions: Classic's companion items (the `classic` domain's `companion` id set)
    m = re.search(r'companion = "1:([^"]*)"', (ROOT / "ACHIEVED_Data_Items" / "Data.lua").read_text(encoding="utf-8"))
    # ... kept when the item's spell (classic-db's item_template) summons one of the client's companion species: that set
    # also holds crests and engineering gadgets that summon a creature
    summons = {int(r["SummonSpellID"]) for r in read_csv("BattlePetSpecies.csv")}
    import achieved_build_items as b
    dump = b.read_dump(sorted((HERE / "out" / "classicdb").glob("ClassicDB_*.sql.gz"))[-1])
    spells = {b.num(r["entry"]): {b.num(r.get(f"spellid_{k}") or 0) for k in range(1, 6)}
              for r in b.rows_as_dicts(dump["item_template"])}
    for i in unpack(m.group(1) if m else ""):
        if spells.get(i, set()) & summons:
            wanted.setdefault(i, ("pet", None, None))
    made = {}
    for spell, r in recipe.items():
        if r.get("item", "").isdigit():
            made.setdefault(int(r["item"]), []).append((spell, r))
    rows = []
    for item, (kind, spell, crec) in sorted(wanted.items()):
        s = src.get(item) or {}
        facts, steps = [], 0
        for q in unpack(s.get("quests")):
            before = chain(q) or leads.get(q, [])
            r = quests.get(q, {})
            facts.append(f"quest {q} {qname(q)!r} (lvl {r.get('level')}, starts {[nname(n) + f' {n}' for n in ids(r.get('startNpcs'))]}"
                         f" items {ids(r.get('startItems'))} objects {ids(r.get('startObjects'))}, ends {[nname(n) + f' {n}' for n in ids(r.get('endNpcs'))]})"
                         + (f" needs first: {[f'{p} {qname(p)}' for p in before]}" if before else "")
                         + (f" chain {in_chain[q]!r}" if q in in_chain else ""))
            steps += 1 + len(before) + (1 if ids(r.get("startItems")) else 0)
        for f, need in ((int(a), int(b)) for a, b in re.findall(r"(\d+):(\d+)", s.get("rep") or "")):
            facts.append(f"reputation {f} {factions.get(f, '?')!r} at standing {need}; vendors "
                         f"{[nname(v) + f' {v}' for v in unpack(s.get('vendors'))]}")
            steps += 2
        for c in unpack(s.get("containers")):
            cs = src.get(c) or {}
            facts.append(f"container {c} {iname(c)!r}: from quests {unpack(cs.get('quests'))}, vendors "
                         f"{unpack(cs.get('vendors'))}, drops {list(unpack_counts(cs.get('drops')))[:5]}, "
                         f"objects {list(unpack_counts(cs.get('objects')))[:5]}, ways {cs.get('ways')}")
            steps += 2
        for w in filter(None, (s.get("ways") or "").split(",")):
            facts.append(f"way {w}")
            steps += 2 if w.split(":")[0] in ("mail", "event", "reward") else 0
        for sp, r in made.get(item, []):
            rec_item = int(r["source"]) if r.get("source", "").isdigit() and int(r["source"]) else 0
            rs = src.get(rec_item) or {}
            how = (f"recipe item {rec_item} {iname(rec_item)!r}: drops {[f'{n} {nname(n)}' for n in list(unpack_counts(rs.get('drops')))[:6]]}"
                   f" dropsBy {[f'{n} {nname(n)}' for n in unpack(rs.get('dropsBy'))[:6]]} world {rs.get('world')}"
                   f" vendors {[f'{n} {nname(n)}' for n in unpack(rs.get('vendors'))[:6]]} quests {unpack(rs.get('quests'))}"
                   f" objects {list(unpack_counts(rs.get('objects')))[:4]} rep {rs.get('rep')} ways {rs.get('ways')}"
                   if rec_item else "taught by a trainer")
            facts.append(f"craft {sp} {r.get('name')!r} (skill line {r.get('skill')}, {r.get('req')}): {how}")
            if rec_item and (rs.get("drops") or rs.get("dropsBy") or rs.get("world") == "1" or rs.get("objects")
                             or rs.get("rep") or rs.get("quests")):
                steps += 2
        if s.get("drops") or s.get("dropsBy"):
            dn = list(unpack_counts(s.get("drops"))) + unpack(s.get("dropsBy"))
            facts.append(f"drops from {[f'{n} {nname(n)}' for n in dn[:6]]}{' ...' if len(dn) > 6 else ''}")
        if s.get("vendors") and not s.get("rep"):
            facts.append(f"vendors {[f'{n} {nname(n)}' for n in unpack(s.get('vendors'))[:6]]}")
        if s.get("objects"):
            facts.append(f"objects {list(unpack_counts(s.get('objects')))[:6]}")
        if crec:
            facts.append(f"collect: spell {spell} source {crec.get('source')!r} past {crec.get('past')!r}")
        rows.append((steps, item, kind, iname(item), facts))
    rows.sort(key=lambda r: (-r[0], r[1]))
    shown = rows if show_all else [r for r in rows if r[0] >= 2]
    for steps, item, kind, name, facts in shown:
        print(f"\n[{steps}] {kind} {item} {name}")
        for f in facts:
            print("    " + f)
    print(f"\n{len(shown)} of {len(rows)} companions, mounts and toys have several steps (score >= 2)")


def dump_facts(item_ids: list) -> None:
    """Everything our data says about the given items, for writing their notes: the item's sources, each quest (our
    record, AllTheThings' and ForeverDB's facts: givers, places, needs), containers, recipes, NPCs with their places."""
    items = load_addon("ACHIEVED_Data_Items")
    qd = load_addon("ACHIEVED_Data_Quests")
    src, coll, recipe = records(items["itemsrc"]), records(items["collect"]), records(items["recipe"])
    npcs, quests, qnpc, qobj = records(items["npcpos"]), records(qd["quest"]), records(qd["qnpc"]), records(qd["qobject"])
    att = json.loads((HERE / "data" / "att_forever.json").read_text(encoding="utf-8"))
    fdb = json.loads((HERE / "data" / "fdb_forever.json").read_text(encoding="utf-8"))
    names = {int(r["ID"]): r["Display_lang"] for r in read_csv("ItemSparse.csv")}
    factions = {int(r["ID"]): r["Name_lang"] for r in read_csv("Faction.csv")}
    areas = {int(r["ID"]): r["AreaName_lang"] for r in read_csv("AreaTable.csv")}
    maps = {int(r["ID"]): r["Name_lang"] for r in read_csv("UiMap.csv")}

    def nname(i):
        i = int(i)
        n = ((npcs.get(i) or {}).get("name") or (qnpc.get(i) or {}).get("name") or att["names"].get(str(i))
                or fdb["names"].get(str(i)) or f"#{i}")
        return n[0] if isinstance(n, list) else n

    def where(i):
        a = att["npcs"].get(str(i))
        return f" @{a[0]},{a[1]} {maps.get(a[2])}" if a and len(a) > 2 else ""

    def quest(q, depth=0, seen=set()):
        if q in seen or depth > 12:
            return
        seen.add(q)
        r, a, f = quests.get(q, {}), att["quests"].get(str(q)) or {}, fdb["quests"].get(str(q)) or {}
        pad = "    " + "  " * depth
        print(f"{pad}quest {q} {r.get('name') or f.get('title')!r} lvl {r.get('level') or f.get('level')} req {r.get('requiredLevel') or f.get('minLevel')}"
              f" zone {areas.get(int(r['zone'])) if r.get('zone', '').lstrip('-').isdigit() and int(r['zone']) > 0 else r.get('zone')}"
              f" races {r.get('races')} side {a.get('races')} cat {a.get('cat')}")
        print(f"{pad}  starts npc {[f'{n} {nname(n)}' for n in ids(r.get('startNpcs'))] or [f'{n} {nname(n)}' for n in a.get('giver', [])]}"
              f" obj {[(o, (qobj.get(o) or {}).get('name')) for o in ids(r.get('startObjects'))]} item {[(i, names.get(i)) for i in ids(r.get('startItems'))]}"
              f" att item {(a.get('item'), names.get(a.get('item') or 0))} ends {[f'{n} {nname(n)}' for n in ids(r.get('endNpcs'))]}"
              f" fdb {f.get('starts')}->{f.get('ends')}")
        print(f"{pad}  places {[(c[0], c[1], maps.get(c[2])) for c in a.get('coords', [])[:3]]} map {maps.get(a.get('map') or 0)}")
        print(f"{pad}  needs {r.get('need')} kills {r.get('kills')} objects {r.get('objects')} rep {r.get('rep')} minRep {r.get('minRep')}"
              f" skill {r.get('skill')} choice {r.get('choice')} reward {r.get('reward')} more {r.get('more')}")
        print(f"{pad}  objective(game text, for reading only): {(r.get('objectives') or f.get('objective') or '')[:300]}")
        pre = ids(r.get("preGroup")), ids(r.get("preSingle")), a.get("pre") or []
        print(f"{pad}  preGroup {pre[0]} preSingle {pre[1]} att pre {pre[2]} next {r.get('nextQuest')}")
        for p in dict.fromkeys(pre[0] + pre[1] + pre[2]):
            quest(p, depth + 1, seen)

    for item in item_ids:
        s = src.get(item) or {}
        print(f"\n== item {item} {names.get(item)!r}")
        for spell, c in coll.items():
            if c.get("item") == str(item):
                print(f"  collect spell {spell}: {c}")
        print(f"  itemsrc: { {k: v for k, v in s.items() if v} }")
        print(f"  att ways {att['ways'].get(str(item))}, att rewards of quests: "
              f"{[q for q, r in att['rewards'].items() if item in r]}")
        for v in unpack(s.get("vendors")):
            print(f"  vendor {v} {nname(v)}{where(v)}")
        for n in list(unpack_counts(s.get("drops"))) + unpack(s.get("dropsBy")):
            print(f"  dropped by {n} {nname(n)}{where(n)}")
        for o in unpack_counts(s.get("objects")):
            print(f"  object {o} {(qobj.get(o) or {}).get('name')}")
        for a_, b_ in re.findall(r"(\d+):(\d+)", s.get("rep") or ""):
            print(f"  reputation {a_} {factions.get(int(a_))} standing {b_}")
        for c in unpack(s.get("containers")):
            cs = src.get(c) or {}
            print(f"  container {c} {names.get(c)!r}: { {k: v for k, v in cs.items() if v} } att ways {att['ways'].get(str(c))}")
            for q in unpack(cs.get("quests")):
                quest(q, 1, set())
            for n in list(unpack_counts(cs.get("drops")))[:8]:
                print(f"      dropped by {n} {nname(n)}")
        for q in unpack(s.get("quests")):
            quest(q, 0, set())
        for sp, r in recipe.items():
            if r.get("item") == str(item):
                ri = int(r["source"]) if r.get("source", "").isdigit() else 0
                rs = src.get(ri) or {}
                print(f"  craft {sp} {r.get('name')!r} skill {r.get('skill')} req {r.get('req')} recipe item {ri} {names.get(ri)!r}: "
                      f"{ {k: v for k, v in rs.items() if v} } att ways {att['ways'].get(str(ri))}")
                for n in list(unpack_counts(rs.get("drops")))[:8] + unpack(rs.get("dropsBy"))[:8]:
                    print(f"      recipe dropped by {n} {nname(n)}{where(n)}")
                for v in unpack(rs.get("vendors")):
                    print(f"      recipe sold by {v} {nname(v)}{where(v)}")
                for q in unpack(rs.get("quests")):
                    quest(q, 1, set())


def check(path: pathlib.Path = NOTES) -> int:
    """The end check (docs/PROMPT-howto-notes.md, check 3), for both languages of every note:
    1. every fact exists in our data (load_notes' rule, repeated here with the full sources);
    2. every name in double quotes is, exactly, a name our data gives one of the note's quest, item or object facts;
    3. every quest, NPC, item and object fact is named in the text by a name our data gives it (the note's own item
       may go unnamed: "the egg");
    4. no NPC name from our data appears in the text unless one of the note's NPC facts has it (names of 2 words or
       more, so an NPC called like a common word can't trip it)."""
    facts = known_facts()
    raw = json.loads(path.read_text(encoding="utf-8"))
    npc_names = {}
    for i, names in facts["npc"].items():
        for nm in names:
            if len(nm.split()) >= 2:
                npc_names.setdefault(nm, set()).add(i)
    problems, n = [], 0
    for item, note in raw.items():
        if item.startswith("_"):
            continue
        n += 1
        mine = {k: {} for k in KINDS}  # kind -> {id: names}
        for fact in note.get("facts", []):
            m = FACT.match(fact)
            if not m or m.group(2) not in facts[m.group(1)]:
                problems.append(f"{item}: fact {fact} is not in our data")
                continue
            mine[m.group(1)][m.group(2)] = facts[m.group(1)][m.group(2)]
        quotable = set().union(*(nm for k in ("quest", "item", "object") for nm in mine[k].values()))
        my_npcs = set().union(*mine["npc"].values()) if mine["npc"] else set()
        for lang in ("en", "de"):
            text = note.get(lang, "")
            for quoted in re.findall(r'"([^"]+)"', text):
                if quoted not in quotable:
                    problems.append(f"{item} ({lang}): \"{quoted}\" is not the name of any quest, item or object among its facts")
            for k in ("quest", "npc", "item", "object"):
                for fid, names in mine[k].items():
                    if k == "item" and fid == item:
                        continue
                    if names and not any(nm and nm in text for nm in names):
                        problems.append(f"{item} ({lang}): {k}:{fid} ({' / '.join(sorted(names))}) is never named in the text")
            # (an NPC may share a quest's or item's name: Lil' Smoky, "Silvermane Stalker" in "Silvermane Stalker Flank")
            for nm in sorted(quotable, key=len, reverse=True):
                text = text.replace(nm, " ")
            for nm in npc_names:
                if re.search(r"(?<![\w'])" + re.escape(nm) + r"(?![\w'])", text) and nm not in my_npcs:
                    problems.append(f"{item} ({lang}): names NPC {nm!r} ({', '.join(sorted(npc_names[nm]))}) without its fact")
    for p in problems:
        print(p)
    print(f"{n} notes, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["candidates"]:
        candidates("--all" in a)
    elif a[:1] == ["facts"]:
        dump_facts([int(x) for x in a[1:]])
    elif a[:1] == ["check"]:
        sys.exit(check())
    else:
        sys.exit(__doc__)
