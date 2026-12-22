# ACHIEVED_Data_Items

Item data for [ACHIEVED](../ACHIEVED): a gear database (slot, quality, item level, required level, classes, armor, weapon
damage, stats) and where each item comes from (creature drops with chances, vendors, quest rewards, chests and nodes,
containers, pickpocketing, and the quest an item starts). It also lists every beast a hunter can tame (family, levels,
rank) for ACHIEVED's Hunter pets page, every creature, item and quest id Classic has (so ACHIEVED can mark what's new in
Forever), the items that may be companion pets (ACHIEVED asks the game which are), and every Classic cooking recipe
(the food it makes, its reagents and skill, trainer or recipe item) for ACHIEVED's Cookbook, plus the recipes of the other
professions (alchemy, blacksmithing, enchanting, engineering, leatherworking, tailoring, first aid, smelting: craft
spell, skill, trainer or recipe item, item made; since 2026-12-11 also how many a craft makes, `yield`, and the
trainer's price, `cost`, both from ForeverDB's Recipes.lua), which ACHIEVED checks against the spells your character knows; and where
creatures live (up to three spawns, side, creature type, rank, levels: every real creature with a spawn since
2026-11-15, for ACHIEVED's This zone page), and since 2026-11-19 each creature drop's own zones (`itemsrc` field
`zones`: the client's zone maps its creatures live in when there are at most 3, else the zones holding at least 30 %
of them; world drops get none). Since 2026-12-10 it also says where creatures roam (`npcroam`, 4,210 creatures): every
other spawn of a creature, how far it wanders from its spawn, its patrol routes, how many of its spots hold it at
once, and for rares the spots ForeverDB's players saw them at in Forever. It is an optional,
load-on-demand data addon: nothing loads until ACHIEVED needs it, and never in combat.

## Where the data comes from

[CMaNGOS classic-db](https://github.com/cmangos/classic-db), commit `de2fcb33cb7339ed5b69c3aea59e1862c4b46336`
(2026-12-09) with every update applied the way CMaNGOS's `InstallFullDB.sh` does (since 2026-12-10, devenv's
`tools/achieved_classicdb.py`: the `Full_DB/ClassicDB_1_12_1_z2815.sql.gz` release, `Updates/`, `Updates/Instances/`,
`ACID/acid_classic.sql`, and from the [CMaNGOS core](https://github.com/cmangos/mangos-classic) (GPL-2.0 or later)
its world database updates, DBC tables and `scriptdev2.sql`; before that the release alone): `item_template`, `creature_template`, the creature,
reference, gameobject, item and pickpocketing loot tables, `gameobject_template`, `npc_vendor`, `quest_template`, `spell_template`, `npc_trainer`(`_template`) and (2026-11-25: the `weapon` and `event` domains)
`creature`, `game_event`, `game_event_creature`, `game_event_quest`, and (2026-12-10: `npcroam`)
`creature_movement`, `creature_movement_template`, `creature_spawn_entry`, `pool_creature`, `pool_creature_template`,
`pool_template`. The two
recipes every cook starts with (Charred Wolf Meat, Roasted Boar Meat) are named in the build script: they come with
the skill in the client's own data, not the dump; so do six leatherworking starters (a profession window on Forever confirmed them).

Gear values from **Forever's server** (since 2026-11-15): Forever's client holds many items as only an id, an icon
and a slot; their levels, stats and effects come from the server when the game asks. ACHIEVED's
`/achieved probe items stats` asked for every weapon and armor piece the client knows (client 1.60.1.70938, again on 1.60.1.70959 on 2026-11-18); the
answers are in `tools/forever_items.json`, and the build lays them over Classic's values: quality, item level,
required level, binding, armor, weapon damage and speed, stats and equip effects for 9,710 Classic items (2,462 of
them read differently than in Classic), plus 3,432 items new in Forever (without sources). Class and race limits,
item sets and every source (drops, vendors, quests, chests) stay Classic's, so ACHIEVED says "Stats from Forever's
server, sources from Classic". Items the server didn't answer for keep Classic's values. In game, ACHIEVED also reads
the client's own values for any item it already has cached, so a later patch shows before a rebuild.

Since 2026-11-18 the build also reads the **client's item tables with the server's hotfixes laid over them**
(`tools/forever_client_items.json`, from the client's shipped Item and ItemSparse tables via wago.tools and its
hotfix cache `DBCache.bin`; `devenv/achieved_dbcache.py`). They agree with the server's answers above on all but 9
values; where they differ, the tables win for quality, item level, required level and binding (they are newer).
The same cache says which items the server has **no row** for: 989 Classic items (Tier 2, Zul'Gurub, Ahn'Qiraj and
Naxxramas pieces, some recipes) on 2026-11-18. They ship as the `notserved` set; ACHIEVED lists them as "Not in the
game yet", and a later rebuild takes them off when the server starts answering for them.

Hunter pets (since 2026-11-20): each family's stat modifiers (health, armor, damage) come from classic-db's
`pet_familystats`; the build reads them by position, as the table's column names swap armor and damage. The family's
role (offense, general, defense) follows from them: damage +5 % or more is offense, more health or +10 % armor is
defense, the rest general (Core Hound and Fox, new in Forever, have no Classic values: offense and general). What a
beast knows when tamed (`tame` field `teaches`) is classic-db's `PetSpellDataId` looked up in the client's
CreatureSpellData table; Forever's client no longer has it, so Classic Era's (client 1.15.9.70576, wago.tools' CSV
export, `tools/classic_creaturespelldata.csv`) stands in. Beasts of a hunter family that can't be tamed and live in the
world are the `untame` list. Forever's own tameable beasts and what each teaches come from AllTheThings' Forever
Beast Training file (`tools/achieved_att_read.py`, `beasts` in `tools/att_forever.json`, MIT): beasts neither
classic-db nor ForeverDB lists join `tame` (20 on 2026-11-20, e.g. Mystmane), ATT's abilities replace Classic's for
every beast it lists, and its zone name, matched to the client's UiMap table, is the `zone` of a beast without
spawn coordinates. Last, the game's own word: the client's creature cache (`creaturecache.wdb`, read by
`tools/achieved_wdb.py` into `tools/forever_creatures.json`) holds the server's answer for every creature the
client met, with a tameable flag; a tameable beast of a hunter family no other source lists joins `tame` (3 on
2026-11-20), with ForeverDB's creature levels where npcpos has none.

Zones (since 2026-11-20, the `zone` domain, for ACHIEVED's Current Zone page): what AllTheThings lists for each zone
and instance of Forever, one record per uiMap: its quests, vendors with their goods (ATT's shared vendor lists and PvP
gear resolved), rares and bosses with their drops, treasures, zone drops, achievements, explorations, flight paths,
reputations and profession trainers, each with its side, classes, required standing and whether it costs honor or
marks (`tools/achieved_att_read.py`, `zones` in `tools/att_forever.json`, MIT; the format is in
`tools/achieved_build_items.py`, `zone_records`). Reputation names are matched to the client's Faction table.
Since 2026-12-03 a zone record's last field, `visits`, lists the quests given in another zone that send you to this
one (ATT's quest `maps`; 842 over 104 maps), and the new `secret` domain holds ATT's Secrets (its `secrets` folder:
hand-written chains such as The Dawn Waker): each secret's name, icon, ATT's text and its steps in order, each step an
object, creature or item with its zones, the items it gives, its side and ATT's step text. The steps no longer show
up in the zones' treasures and other lists. What AllTheThings marks as not live in Forever's build (its `timeline`: created but not added yet, or removed)
is left out with everything under it (2026-12-22: the Abyssal Council and the Wind Stones).

Since 2026-11-22, also for Current Zone:
- `itemsrc` field `only`: the zone (uiMap) that holds every creature dropping an item, when two or more creatures
  drop it and each has a place (a classic-db spawn in the client's zone rectangles, else AllTheThings' coordinates).
  Current Zone lists such items as zone drops.

Since 2026-12-10, zones by the client's terrain (`tools/achieved_terrain.py`): zone rectangles overlap at the borders,
so a spawn's zone is the one its ground names (each 33-yard ground chunk of the map files carries its area; the area's
top parent is the zone). Ironforge and Undercity, which no ground names (they are buildings), win inside their
rectangles. This decides `itemsrc` `zones` / `only`, and a spot in two or more zone rectangles in `npcpos` `spawns` and
`npcroam` `more` / `seen` carries its zone: `0:-9931:573@1429` (ACHIEVED reads it since 2026-12-10; older versions
place it as before). The map files are read from the installed client with wow-cli (wow-ui-sim's CASC reader) once
per client build.

Since 2026-12-09:
- `howto`: hand-written "How to get it" notes, by item, in English and German (`en`, `de`), for 29 companions,
  mounts and toys whose way in takes several steps (quest chains, holidays, a reputation, a container, a recipe that
  drops). Our own words, written from facts in this addon's and its siblings' data: every note names the ids it rests
  on in `tools/howto_notes.json`, and the build refuses a note whose facts our data doesn't have
  (`tools/achieved_howto.py`). Quest, item and NPC names are the game's.
- `itemsrc` field `dropsBy` (creatures that drop the item, chance unknown) also takes, since 2026-12-11, where
  ForeverDB's players looted items that start a quest (its `qfItemSrc`: each source's share of the loots, which is
  no chance per kill, so only the creature is kept), when we listed no such creature: 34 droppers of 19 items. Its 3
  objects we lack aren't added (an object is shown with its chance).
- `itemsrc` field `ways`: how an item AllTheThings lists without a vendor, quest or creature is had, as short codes
  (`bm` the Black Market Auction House, `promo:<pack>`, `mail:<holiday>`, `event:<holiday>`, `reward:<instance Map
  id>`). Only codes from that closed set get in; ACHIEVED words them itself, no AllTheThings text is kept. 228 items,
  among them companions, mounts and toys whose only source this is.
  Since 2026-12-11 also classic-db's mailed items (`mail_loot_template`): `mailq:<quest>` for an item a quest sends
  in the mail after you hand it in (`quest_template.RewMailTemplateId`), `mail` for one something else sends (19 items).
- `collect` field `past`: for a mount or companion nobody names a source for (ForeverDB, the item sources, a
  profession), what AllTheThings' Classic data says of its item: `nyi` (never implemented), `removed:<patch>`,
  `added:<patch>` (after Classic). From `tools/att_classic.json` (`achieved_att_classic.py`, MIT); 31 records.
- `teach`: the craft spells each profession trainer teaches, from classic-db's `npc_trainer` rows and the
  `npc_trainer_template` its creature points to (a teaching spell is followed to the craft spell it teaches).
  Since 2026-12-15 also the profession ranks it teaches (`trainspell`) and, for a trainer of the Apprentice rank,
  what comes with the profession (the client's SkillLineAbility, "learned with the skill": Handstitched Leather
  Boots, Find Herbs, Smelting, Basic Campfire ...; `devenv/data/skill_starters.json`). Since 2026-12-16 also what
  AllTheThings says a trainer of each of its ranks teaches (its Forever professions files: Forever's own trainer
  recipes, such as the First Aid Minor Healing Potion).
  Since 2026-12-11 each record ends with `display`, the trainer's model (classic-db's creature_template, the first
  non-zero DisplayId1-4) for its face in ACHIEVED's lists; 252 trainers, 57 of them with no recipe list and so a
  record of `display` alone.
- `trainer`: the profession trainers per skill line (12 lines, 317 trainers): classic-db's `npc_trainer` rows whose
  skill is a profession, joined (since 2026-12-11) by ForeverDB's `profTrainers` (NPCs.lua): Herbalism's and
  Skinning's trainers, whose classic-db rows name no skill, and Forever's own trainers, which classic-db lacks (101
  in all). Forever's own have no model in classic-db or the client's Creature table: ACHIEVED shows the face it met.
- `entrance`: each dungeon's and raid's name (the client's Map table), the zones AllTheThings places its entrance in,
  and the world positions of classic-db's `areatrigger_teleport` triggers into it (their places from the client's
  AreaTrigger table, Forever's and Classic Era's 1.15.9.70576 from wago.tools). ACHIEVED places those positions with
  the game's own map lookup.

Since 2026-12-08:
- `grimoire`: each warlock Grimoire (61) with the spell it teaches, the demon that learns it (imp, voidwalker,
  succubus, felhunter; `warlock` for the two that teach the warlock itself, Inferno and Ritual of Doom), the spell's
  name and rank: the item's use spell in `spell_template` followed to the spell it learns (effect 36).
- `trainspell`: what trainers teach besides recipes and weapon skills (1,409 spells: class spells, poisons, profession
  ranks, riding, beast training), each with the trainer kind (classic-db's `TrainerType`), the trainer's class, the
  skill line and level a row needs, name, rank and every trainer teaching it. ACHIEVED doesn't count these as
  collectibles (the user's call); the data is there for other uses.
- `beasttrain` (since 2026-12-17): each Beast Training rank a hunter can learn in Forever (155 of 32 abilities), by
  the hunter's teaching spell: the ability's name, rank, the pet's spell, the pet level it needs, training points,
  and how it's learned (`start`: comes with Beast Training; `trainer`: a pet trainer, see `trainspell`; `tame`: from a
  tamed beast that knows it, see `tame`'s teaches). From the WoW: Forever client's own tables (SkillLineAbility,
  SpellEffect, SpellName).

Since 2026-12-10, `tame` and `untame` end with `display`: each beast's model (classic-db's creature_template DisplayId1-4, the first set), for Hunter pets' cards; 599 beasts, none for the 44 only AllTheThings or ForeverDB know.

`iname` (since 2026-12-11): every item's name (26,142, English), for ACHIEVED's search: the game client's own item table with Forever's hotfixes (`tools/forever_client_items.json`), else classic-db's. `Names_deDE.lua` holds `inamede`, the German names where they differ (18,000; the client's ItemSparse in deDE from wago.tools), and stops at its first lines unless ACHIEVED shows German. Forever's server-only items have English names only: only the hotfix cache knows them, in the client's language. Blizzard's game data.

`disenchant` (since 2026-12-11): what gear disenchants into, from classic-db's `disenchant_loot_template` (37 tables, one per item level and quality band, "item:chance:min:max" with the chance in hundredths of a percent); `gear`'s last field `de` names the table (6,648 items, from `item_template.DisenchantID`).

`suffixpool` and `suffix` (since 2026-12-12): the random "of the ..." bonuses an item can drop with, from the game client's own tables (Forever's item bonus trees: ItemXBonusTree, ItemBonusTreeNode, ItemBonus, ItemNameDescription, with Forever's hotfixes; `tools/forever_client_items.json`'s `suffixes`). `gear`'s last field `rand` names the item's pool (1,774 items, 68 pools); a pool lists its bonus lists, a `suffix` record is a list's name, its stats ("stat:share", the share of the item's stat budget in 1/10000) and its German name (300 lists, 49 names). Blizzard's game data.

`npcuse`, `objuse`, `cname`, `repkill` (since 2026-12-12, for ACHIEVED's Database): per creature the items it sells and has in its pockets (itemsrc turned round), the reputation a kill gives (classic-db's `creature_onkill_reputation`, "faction:value:max standing[:side]") and the class it trains (classic-db's class trainers, then ForeverDB's `classTrainers`); per object what it holds ("gap=chance", its 20 best, and how many in all); every creature name `npcpos` lacks (classic-db, the client's creature cache: 3,890); per faction the creatures whose kill gives it reputation (18 factions). `trainspell` also names Forever's own class trainers (ForeverDB's `classTrainers` that classic-db lists for no spell: 70) as trainers of their class's spells. `tools/achieved_npc_use.py` builds them.

`itemuse` (since 2026-12-11): what each item is used for, turned round when the data is built (`tools/achieved_item_use.py`), so the game never searches every recipe: the craft spells that use it as a reagent or a tool, the recipes it teaches, what its container holds, the Merchant's Favor crates it fills, and the spells that make it (4,884 items, about 0.14 MB).

Since 2026-12-10, `price` (17,672 items): what a vendor pays for one (`sell`), and for the 2,563 items some vendor sells (`itemsrc` vendors) what it charges for `count` of them (`buy`, before any reputation discount; `count` left out when 1). Both from the game client's own item table (ItemSparse's SellPrice, BuyPrice and VendorStackCount, Forever's hotfixes laid over: `tools/forever_client_items.json` from `achieved_dbcache.py --items`). Items worth nothing to a vendor and sold by none get no record.

Since 2026-11-24, `vendor`: what kind of vendor each NPC is (one of 15 kinds such as armor, food or profession
supplies) and whether it repairs, for a second icon on ACHIEVED's vendor rows. The kind comes from the vendor's
subtitle (ForeverDB's, else classic-db's `SubName`, else AllTheThings'), or from what it mostly sells when it has none;
the repair bit is classic-db's `NpcFlags` (`tools/achieved_vendor_types.py`).

**Data from warcraft.wiki.gg contributors (https://warcraft.wiki.gg)**, since 2026-12-09: creatures' drops (165) and vendors' goods (112) the other sources don't list, items that start a quest (7), and places for 243 of Forever's creatures in `npcpos` (plus names for 79 droppers and sellers it can't place). Read from the wiki's Forever pages (infoboxes, lists and links; no text) by `tools/achieved_wiki_read.py` and `tools/achieved_wiki_parse.py` into `tools/wiki_forever.json`, merged by `tools/achieved_wiki_apply.py` only where the other sources have nothing. The wiki's content is CC BY-SA 4.0; see `WIKI-NOTICE.txt`.

Since 2026-12-14 items of Classic's seasons (Season of Discovery, a few of Season of Mastery) that are still in Forever's client but that nothing in Forever uses are left out of the item names (`iname`), and their gear is in the `classic` domain's unobtainable and leftover sets: 1,217 items, 73 of them gear, found by `tools/achieved_leftovers.py` from the client's own item tables (wago.tools; Blizzard's game data).

## License

GPL-3.0, like its source (see `LICENSE.md`). ACHIEVED itself is MIT and a separate addon; this one only hands its data
to ACHIEVED through `ACHIEVED:AddData`. World of Warcraft content belongs to Blizzard; see classic-db's `COPYRIGHT.md`.

For Forever's own items, the vendors that sell them and the quests that reward them also come from **AllTheThings**
(https://github.com/ATTWoWAddon/AllTheThings, MIT, Copyright (c) 2026 AllTheThings WoW Addon; its licence is
`ATT-LICENSE.txt`), read from ATT's Forever source files by `tools/achieved_att_read.py` (`tools/att_forever.json`),
with its vendors' names. ATT's drops have no chances, so they are left out. ATT's code is not used.

**Data from ForeverDB.net (https://foreverdb.net):** where Forever's vendors and trainers stand (the ones its players
saw in Forever), and Forever's profession table (its recipes, the skill they need, reagents, where they're learned,
the skill-up points, crafting stations; laid over classic-db's recipes by `achieved_build_items.fdb_recipes`), and
items' vendors, reputation rewards and the drops it names (`achieved_build_items.fdb_item_sources`), Forever's camp
crafts of every profession (`camp`: rank, reagents, tier, effect; `fdb_camp`) and Merchant's Favor (`favor`: the
Commerce Authority's shops, what each sells and for how much, the standing a good needs; `favorcrate`: the Waylaid
Crates, the Favor each earns and the goods that fill it; `fdb_favor`), and its rares: their respawn times, the spots
its players saw them at in Forever and how many spots hold one at once (`npcroam`, `npc_roam`), from the data in ForeverDB's addon (GPL-3.0 with an attribution term, see `FDB-NOTICE.txt` and
`FDB-LICENSE.txt`; `tools/achieved_fdb_read.py`, `tools/fdb_forever.json`). Their map positions, and ATT's, are turned
into world coordinates with the client's UiMapAssignment table. ForeverDB's code and its website's API are not used.

## Rebuilding

The build scripts are included in `tools/` (`achieved_build_items.py` explains the format; it uses the loot rules from
`achieved_build_loot.py` and the ID packing from `achieved_build_data.py`).

```
python -I tools/achieved_classicdb.py   # (a MariaDB install; writes ClassicDB_current.sql.gz)
python -I tools/achieved_build_items.py ClassicDB_current.sql.gz <folder above this one> --commit <classic-db commit>
```

Then copy classic-db's `LICENSE.md` next to the output.
