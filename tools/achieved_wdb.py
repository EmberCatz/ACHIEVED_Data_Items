"""Read Forever's creature cache (creaturecache.wdb) into data/forever_creatures.json (2026-11-20, the Hunter pets page).

    .venv\\Scripts\\python -I achieved_wdb.py [path to creaturecache.wdb]

The client keeps the server's answer for every creature it has met in _forever_/Cache/WDB/<locale>/creaturecache.wdb:
its name, CreatureTypeFlags (bit 0: a hunter can tame it), creature type, family and classification. It only holds the
creatures this client has seen, so it grows as you play; re-run it before a data build. The game's own data, read from
the player's install like DBCache.bin (achieved_dbcache.py); nothing is sent anywhere.

Format (worked out against known creatures, build 1.60.1.70959): "BOMW", build u32, locale (4 bytes, reversed), then
12 more header bytes; records of (id u32, size u32, data[size]) until a zero id and size. A record's data: 15 bytes of
bit-packed string lengths (byte 7 non-zero: a second name, the plural, follows the first), the name from byte 15 (zero
ended), then after the name(s): flags u32 (bit 0 tameable), flags2 u32, 4 bytes, type u8 at +12, family u16 at +13,
classification u8 at +17 (0 normal, 1 elite, 2 rare elite, 3 boss, 4 rare).

Writes {"build", "creatures": {npc: [name, tameable 0/1, type, family, classification]}}.
"""
import json
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
CACHE = pathlib.Path(r"C:\Program Files (x86)\World of Warcraft\_forever_\Cache\WDB\enUS\creaturecache.wdb")
OUT = HERE / "data" / "forever_creatures.json"
ZERO = bytes(1)


def read(raw: bytes) -> dict:
    if raw[:4] != b"BOMW":
        raise ValueError("not a creature cache (no BOMW)")
    build = struct.unpack_from("<I", raw, 4)[0]
    out, p = {}, 24
    while p + 8 <= len(raw):
        npc, size = struct.unpack_from("<II", raw, p)
        if npc == 0 and size == 0:
            break
        rec = raw[p + 8:p + 8 + size]
        p += 8 + size
        try:
            end = rec.index(ZERO, 15)
            name = rec[15:end].decode("utf-8", "replace")
            if rec[7]:  # a second name (the plural) follows
                end = rec.index(ZERO, end + 1)
            at = end + 1
            flags = struct.unpack_from("<I", rec, at)[0]
            out[npc] = [name, flags & 1, rec[at + 12], struct.unpack_from("<H", rec, at + 13)[0], rec[at + 17]]
        except (ValueError, struct.error, IndexError):
            continue  # a record this layout doesn't fit: left out
    return {"build": build, "creatures": out}


def main() -> None:
    path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else CACHE
    got = read(path.read_bytes())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"build": got["build"], "creatures": {str(k): v for k, v in sorted(got["creatures"].items())}},
                              ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    c = got["creatures"]
    print(f"creaturecache.wdb (build {got['build']}): {len(c):,} creatures, {sum(1 for v in c.values() if v[1]):,} "
          f"tameable: {OUT}")


if __name__ == "__main__":
    main()
