"""What kind of vendor each NPC is (2026-11-24, the user's ask: a second icon per vendor by what it sells).

vendor_records(data, att, fdb) -> {npc: "kind|repair"} for every vendor of classic-db (npc_vendor + its template),
AllTheThings' Forever vendors and ForeverDB's. `kind` is one of KINDS, picked from the vendor's subtitle (ForeverDB's
first, then classic-db's SubName, then ATT's) by RULES (the first rule with a keyword in the subtitle wins; order
matters), else from what it mostly sells (BY_CLASS). `repair` is classic-db's NpcFlags repair bit (16384; checked
against armorers, weaponsmiths and bowyers: 16388 = vendor + repair); Forever-only vendors have 0. `lines` (2026-11-24,
the user's ask): the professions (skill lines) whose recipes it sells, most recipes first: item class 9, its subclass
naming the profession (RECIPE_LINE; classic-db's item_template, else the client's Item table for Forever's items).
The grouping was reviewed subtitle by subtitle with the user (Desktop export, 2026-11-24): 15 kinds over 311 subtitles.
"""
import collections

REPAIR = 16384
KINDS = ("supplies", "food", "armor", "weapons", "general", "ranged", "reagents", "faction", "other", "books",
         "fishing", "holiday", "mounts", "bags", "pets")

RULES = [
    ("other", ["tabard"]),
    ("holiday", ["smokywood", "firework", "hallow", "darkmoon"]),
    ("mounts", ["breeder", "handler", "mount", "mechanostrider", "horse", "harness", "riding", "wintersaber"]),
    ("faction", ["quartermaster", "supply officer", "morale officer", "argent dawn", "thorium", "explorers",
                 "brotherhood of the light", "zandalar"]),
    ("pets", ["kitten", "pupp", "cat lady", "snake", "prairie dog", "cockroach", "owl trainer", "kennel"]),
    ("fishing", ["fish", "tackle", "bait"]),
    ("bags", ["bag", "sack", "basket"]),
    ("books", ["recipe", "book", "librar", "lorekeeper", "scribe", "knowledge", "demon"]),
    ("reagents", ["reagent", "poison", "potion", "arcane"]),
    ("weapons", ["weapon", "blade", "axe", "mace", "staff", "staves", "sword", "wand", "thrown"]),
    ("ranged", ["bow", "gun", "fletch", "ammunition", "arrow"]),
    ("general", ["general goods", "general supplies"]),
    ("supplies", ["trade", "suppl", "enchant", "engineer", "alchem", "herbalis", "mining", "blacksmith", "metalsmith",
                  "leatherwork", "tailoring", "tools"]),
    ("armor", ["armor", "armour", "clothier", "robe", "cobbler", "hatter", "shield", "plate", "mail ", "dress",
               "fashion", "tailor", "leather"]),
    ("food", ["innkeeper", "food", "drink", "baker", "bread", "butcher", "meat", "bar", "waitress", "cook", "chef",
              "fruit", "cheese", "mushroom", "fungus", "wine", "vintner", "merlot", "ale and", "pie vendor",
              "ice cream", "treats", "beverage", "mustard", "drunk"]),
    ("general", ["general", "merchant", "salesman", "trader", "tradeswoman"]),
]
# a recipe item's subclass -> its profession's skill line (0 = books: none)
RECIPE_LINE = {1: 165, 2: 197, 3: 202, 4: 164, 5: 185, 6: 171, 7: 129, 8: 333, 9: 356}
# item_template class -> kind, for vendors without a usable subtitle
BY_CLASS = {2: "weapons", 4: "armor", 9: "books", 7: "supplies", 5: "reagents", 6: "ranged", 11: "ranged", 1: "bags",
            0: "food"}


def kind_of(subtitle: str, classes: collections.Counter) -> str:
    s = (subtitle or "").lower()
    if s in ("null", "\\n"):
        s = ""
    if len(s) > 3 and any(c.isalpha() for c in s):  # (a few SubNames are garbage like "B#:")
        for kind, words in RULES:
            if any(w in s for w in words):
                return kind
        if "trainer" not in s:
            return "other"
    if not classes:
        return "other"
    return BY_CLASS.get(classes.most_common(1)[0][0], "other")


def vendor_records(data, att: dict | None, fdb: dict | None, client_items: dict | None = None) -> dict:
    from achieved_build_items import num, rows_as_dicts, vendor_pairs
    goods = collections.defaultdict(set)
    for npc, item in vendor_pairs(data):
        goods[npc].add(item)
    for npc, items in ((att or {}).get("vendors") or {}).items():
        goods[int(npc)].update(int(i) for i in items)
    for item, npcs in ((fdb or {}).get("sold") or {}).items():
        for npc in npcs:
            goods[int(npc)].add(int(item))
    item_class, item_sub = {}, {}
    for i, rec in ((client_items or {}).get("items") or {}).items():
        item_class[int(i)], item_sub[int(i)] = rec.get("class"), rec.get("sub")
    for r in rows_as_dicts(data["item_template"]):
        item_class[num(r["entry"])], item_sub[num(r["entry"])] = num(r["class"]), num(r["subclass"])
    title, flags = {}, {}
    for r in rows_as_dicts(data["creature_template"]):
        e = num(r["Entry"])
        title[e] = str(r.get("SubName") or "")
        flags[e] = num(r.get("NpcFlags") or 0)
    for npc, rec in ((att or {}).get("names") or {}).items():
        if len(rec) > 1 and rec[1] and not title.get(int(npc)):
            title[int(npc)] = rec[1]
    for npc, rec in ((fdb or {}).get("vendors") or {}).items():
        if rec[1]:
            title[int(npc)] = rec[1]
    out = {}
    for npc, items in goods.items():
        if not items:
            continue
        classes = collections.Counter(item_class[i] for i in items if i in item_class)
        kind = kind_of(title.get(npc, ""), classes)
        lines = collections.Counter(RECIPE_LINE[item_sub[i]] for i in items
                                    if item_class.get(i) == 9 and item_sub.get(i) in RECIPE_LINE)
        rec = [kind, "1" if flags.get(npc, 0) & REPAIR else "", ",".join(str(l) for l, _ in lines.most_common())]
        out[npc] = "|".join(rec).rstrip("|")
    return out
