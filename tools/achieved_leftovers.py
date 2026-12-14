"""Items of Classic's seasons (Discovery, a few of Mastery) still in Forever's client (2026-12-14, the user's ask: "clean up the leftover items").

    .venv\\Scripts\\python -I achieved_leftovers.py        makes data/sod_items.json again (wago.tools, cached downloads)

Forever's client was made from Season of Discovery's, so it knows about 1,900 items Classic never had. Some are used in
Forever, most are not (runes, Waylaid Supplies, the Nightmare Incursions' papers). find() names the ones that are not,
and only when everything says so:
  - Season of Discovery's client had the item (data/sod_items.json: one build per 1.15 patch), Classic didn't;
  - Forever left its row as it was in one of those patches. An item Blizzard changed stays, unless all it does is start a
    quest none of our sources has (the Nightmare Incursions' papers);
  - Forever's server sends no row of its own for it (achieved_dbcache's `server`);
  - no source of ours names it: itemsrc, AllTheThings, ForeverDB, Drop Tables, warcraft.wiki.gg, the quests;
  - it is no mount or pet (a promotion's may still be handed out) and no item from before the seasons (FIRST: the WoW
    Token, the Panda Collar);
  - no other piece of its item set passes any of these (the dungeon sets come in several versions).
Run with every build, so an item comes back by itself the day a source lists it. Without one of the sources it names
none. The build (achieved_build_items.py) leaves their names out of `iname` (the Database's search) and puts the gear
into the `classic` domain's unobtainable and leftover sets.
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "data" / "sod_items.json"
# the last build of each Season of Discovery patch (wago.tools' wow_classic_era list)
BUILDS = ("1.15.1.53495", "1.15.2.55140", "1.15.3.56626", "1.15.4.57134", "1.15.5.58555", "1.15.6.59415",
          "1.15.7.63696", "1.15.8.67156", "1.15.9.70576")
FIRST = 189000  # the first item id of Classic's seasons (Season of Mastery's, 1.14)
MISC, RARE = 15, 3  # mounts and companions are rare Miscellaneous items; the client's table has no subclass for them
COLUMNS = ("Display_lang", "ItemLevel", "RequiredLevel", "OverallQualityID", "SellPrice")
FIELDS = ("name", "ilvl", "req", "quality", "sell")  # the same in forever_client_items.json


def extract(classic: set) -> dict:
    """{item: [its different rows, oldest first]} of every item those clients had and Classic didn't"""
    import achieved_dbcache as dbcache
    out = {}
    for build in BUILDS:
        for iid, r in dbcache.shipped("ItemSparse", build).items():
            if iid not in classic:
                row = [str(r[c]) for c in COLUMNS]
                if row not in out.setdefault(iid, []):
                    out[iid].append(row)
    return out


def numbers(v):
    """every number in a piece of JSON, keys too"""
    if isinstance(v, dict):
        for k, x in v.items():
            yield from numbers(k)
            yield from numbers(x)
    elif isinstance(v, list):
        for x in v:
            yield from numbers(x)
    elif isinstance(v, (int, str)) and not isinstance(v, bool):
        yield from (int(n) for n in re.findall(r"\d{4,7}", str(v)))


def quest_data(path: pathlib.Path) -> tuple[set, set]:
    """(the items the quests in ACHIEVED_Data_Quests ask for, give or start from, the quests it has)"""
    import achieved_quest_facts as facts
    items, quests = set(), set()
    text = path.read_text(encoding="utf-8")
    start = text.index('AddData("quest"')
    end = text.find("AddData(", start + 10)
    for q, rec in re.findall(r'^\t\t\[(\d+)\] = "(.*)",$', text[start:end if end > 0 else len(text)], re.M):
        quests.add(int(q))
        f = facts.unpack(rec)
        for k in ("need", "choice", "reward", "more", "startItems"):
            items |= set(facts.ids_of(f[k]))
    return items, quests


def used(sources, att: dict, fdb: dict, wiki: dict, droptables: dict, quest_items: set) -> set:
    """Every item some Forever source names"""
    out = {int(i) for i in sources} | set(quest_items) | {int(i) for i in wiki.get("items") or {}}
    for kind in ("vendors", "drops", "rewards"):
        out |= {i for lst in (att.get(kind) or {}).values() for i in lst}
    for kind in ("ways", "parts", "zones", "secrets"):
        out |= set(numbers(att.get(kind) or {}))
    out |= {int(i) for k in ("sold", "itemFacts", "questDrops") for i in fdb.get(k) or {}}
    out |= {int(i) for lst in (fdb.get("loot") or {}).values() for i in lst}
    out |= {int(i) for lst in (fdb.get("seenBy") or {}).values() for i in lst}
    for k in ("recipes", "collections", "camp", "favor", "bossLoot", "questItemSrc"):
        out |= set(numbers(fdb.get(k) or {}))
    for mob in (droptables.get("mobs") or {}).values():
        out |= {int(i) for i in mob[1]}
    return out


def find(sod: dict, client: dict, classic: set, live: set, quests: set) -> set:
    """sod: extract()'s; client: forever_client_items.json's items; live: used()'s; quests: the quests we have."""
    left, real = set(), set()
    for key, c in client.items():
        iid = int(key)
        rows = sod.get(key) if iid not in classic else None
        if (not rows or iid < FIRST or iid in live or c.get("server")
                or c.get("class") == MISC and (c.get("quality") or 0) >= RARE):
            real.add(iid)
            continue
        same = [str(c.get(f)) for f in FIELDS] in rows
        dead_start = bool(c.get("quest")) and c["quest"] not in quests and c.get("class") == 12
        (left if same or dead_start else real).add(iid)
    sets = {client[str(i)].get("set") for i in real if client[str(i)].get("set")}
    return {i for i in left if client[str(i)].get("set") not in sets}


def leftovers(folder: pathlib.Path, client: dict, classic: set, sources, att, fdb, wiki, quests_lua: pathlib.Path) -> set:
    """find() on the extracts beside `folder`'s forever_items.json; nothing without every source"""
    sod, dt = folder / OUT.name, folder / "droptables.json"
    if not (att and fdb and wiki and sod.exists() and dt.exists() and quests_lua.exists()):
        return set()
    quest_items, quests = quest_data(quests_lua)
    live = used(sources, att, fdb, wiki, json.loads(dt.read_text(encoding="utf-8")), quest_items)
    return find(json.loads(sod.read_text(encoding="utf-8")), client["items"], classic, live, quests)


def main() -> None:
    sys.path.insert(0, str(HERE))
    import achieved_build_items as items
    import achieved_watch as watch
    data = items.read_dump(watch.DUMP)
    classic = {items.num(r["entry"]) for r in items.rows_as_dicts(data["item_template"])}
    rows = extract(classic)
    OUT.write_text(json.dumps({str(k): v for k, v in sorted(rows.items())}, ensure_ascii=False, separators=(",", ":")),
                   encoding="utf-8")
    print(f"{len(rows):,} items of Season of Discovery's clients that Classic didn't have: {OUT}")


if __name__ == "__main__":
    main()
