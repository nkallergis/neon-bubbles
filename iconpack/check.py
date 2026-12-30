"""Checks apps.json before a build, so mistakes fail early with a clear message."""
import json, re
from render import HERE, HUES
errors, symbols, comps = [], {}, {}
for a in json.loads((HERE / "apps.json").read_text()):
    n = a.get("name", "?")
    if a.get("color") not in HUES: errors.append(f"{n}: color must be one of {', '.join(HUES)}")
    s = a.get("symbol", "")
    if not (HERE / f"symbols/{s}.svg").exists(): errors.append(f"{n}: iconpack/symbols/{s}.svg does not exist")
    if s in symbols: errors.append(f"{n}: symbol '{s}' is already used by {symbols[s]}")
    symbols[s] = n
    for c in a.get("components", []):
        if not re.fullmatch(r"[\w.]+/[\w.$\-]+", c): errors.append(f"{n}: '{c}' should look like package/activity")
        if c in comps: errors.append(f"{n}: {c} is already used by {comps[c]}")
        comps[c] = n
if errors: raise SystemExit("\n".join("ERROR " + e for e in errors))
print(f"apps.json is fine: {len(symbols)} icons, {len(comps)} components")
