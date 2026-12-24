#!/usr/bin/env python3
"""Checks the live content and writes manifest.json. Run it with --check to only look."""
import hashlib, json, re, struct, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
MAX_FILE, MAX_ALL = 12 << 20, 80 << 20
KINDS = {"sounds": ".ogg", "models": ".toy", "pictures": ".png"}
bad = []

def files():
    out = [ROOT / "game.json"]
    for folder, ext in KINDS.items():
        for p in sorted((ROOT / folder).rglob("*")):
            if p.is_dir() or p.name == ".gitkeep": continue
            if p.suffix != ext: bad.append(f"{p.relative_to(ROOT)}: only {ext} files belong in {folder}/"); continue
            if not re.fullmatch(r"[A-Za-z0-9_/.-]+", p.relative_to(ROOT).as_posix()): bad.append(f"{p.name}: use letters, numbers, - and _ in file names"); continue
            out.append(p)
    return out

def toy(d):
    """reads the model all the way through, so a cut-off file is caught here and not in players' games"""
    try:
        if d[:4] != b"TOY1": return False
        at = 4
        def num():
            nonlocal at
            v = struct.unpack_from("<i", d, at)[0]; at += 4
            if v < 0: raise ValueError
            return v
        for _ in range(num()):
            size = num(); at += size + 12; verts, idx = num(), num(); at += verts * 36 + idx * 4
        for _ in range(num()):
            size = num(); at += size + 12
        return at == len(d)
    except Exception: return False

def look(p):
    d = p.read_bytes(); n = p.relative_to(ROOT).as_posix()
    if len(d) > MAX_FILE: bad.append(f"{n}: larger than 12 MB")
    if p.suffix == ".ogg" and (d[:4] != b"OggS" or b"vorbis" not in d[:200]): bad.append(f"{n}: not an Ogg Vorbis sound (an .mp3 must be converted, not renamed)")
    if p.suffix == ".png" and d[:8] != b"\x89PNG\r\n\x1a\n": bad.append(f"{n}: not a PNG picture")
    if p.suffix == ".toy" and not toy(d): bad.append(f"{n}: not a complete .toy model")
    return {"path": n, "sha256": hashlib.sha256(d).hexdigest(), "size": len(d)}

def settings():
    try: g = json.loads((ROOT / "game.json").read_text(encoding="utf-8"))
    except Exception as e: bad.append(f"game.json: {e}"); return
    old = None
    try: old = json.loads(subprocess.run(["git", "show", "origin/main:game.json" if "--check" in sys.argv else "HEAD~1:game.json"], cwd=ROOT, capture_output=True, check=True, text=True, encoding="utf-8").stdout)
    except Exception: pass
    for k in ("fighters", "hats", "paints", "moves"):
        ids = [i.get("id") for i in g.get(k, [])]
        if None in ids or len(set(ids)) != len(ids): bad.append(f"game.json: every entry in {k} needs its own id")
        if len(ids) > 30: bad.append(f"game.json: {k} can hold 30 at most")
        for i in g.get(k, []):
            if not isinstance(i.get("price", 0), int): bad.append(f"game.json: the price of {i.get('id')} must be a whole number")
            if "color" in i and not re.fullmatch(r"[0-9A-Fa-f]{6}", str(i["color"])): bad.append(f"game.json: the color of {i.get('id')} must look like FF5A2E")
        if old:
            was = [i.get("id") for i in old.get(k, [])]
            if ids[:len(was)] != was: bad.append(f"game.json: don't remove or reorder {k}, players own them by position. Add new ones at the end")
    news = g.get("whatsNew", [])
    if len({n.get("id") for n in news}) != len(news) or not all(n.get("id") and n.get("title") for n in news): bad.append("game.json: every whatsNew entry needs its own id and a title")
    for n in news:
        if len(n.get("title", "")) > 34: bad.append(f"game.json: whatsNew title '{n.get('title')}' is longer than 34 letters")
        if not 1 <= len(n.get("lines", [])) <= 6 or any(len(l) > 110 for l in n.get("lines", [])): bad.append(f"game.json: whatsNew {n.get('id')} needs 1 to 6 lines of at most 110 letters")
    if old and news and g != old and old.get("whatsNew") and news[0].get("id") == old["whatsNew"][0].get("id"): print("NOTE  no new whatsNew entry on top, so players won't be told about this update")
    for j in g.get("jobs", []):
        if "{0}" not in j.get("text", "") or not isinstance(j.get("goal"), int) or j.get("kind") not in range(10): bad.append(f"game.json: job '{j.get('text')}' needs {{0}} in its text, a whole goal and a kind from 0 to 9")
    server = g.get("online", {}).get("server", "")
    if server and not re.fullmatch(r"wss://[A-Za-z0-9.-]+/play", server): bad.append("game.json: online.server must look like wss://address/play, or be empty to switch online play off")
    for k, lo, hi in (("roundSeconds", 30, 600), ("hearts", 1, 3), ("objectsAtStart", 20, 120)):
        v = g.get("rules", {}).get(k, lo)
        if not isinstance(v, (int, float)) or not lo <= v <= hi: bad.append(f"game.json: rules.{k} must be from {lo} to {hi}")

settings(); entries = [look(p) for p in files() if p.exists()]
if sum(e["size"] for e in entries) > MAX_ALL: bad.append("all files together are larger than 80 MB")
if bad: print("\n".join("PROBLEM  " + b for b in bad)); sys.exit(1)
ident = hashlib.sha256("".join(e["path"] + e["sha256"] for e in entries).encode()).hexdigest()[:12]
if "--check" not in sys.argv: (ROOT / "manifest.json").write_text(json.dumps({"id": ident, "needs": 1, "files": entries}, indent=1) + "\n", encoding="utf-8", newline="\n")
print(f"OK  {len(entries)} files, update {ident}")
