"""Writes the files launchers read: appfilter.xml (app -> icon) and drawable.xml (icon list)."""
import json
from xml.sax.saxutils import quoteattr
from render import HERE, HUES, slug
apps = json.loads((HERE / "apps.json").read_text())
L = ['<?xml version="1.0" encoding="utf-8"?>', "<resources>",
     "  <iconback " + " ".join(f'img{i+1}="iconback_{i}"' for i in range(len(HUES))) + "/>",
     '  <iconmask img1="iconmask"/>', '  <scale factor="0.62"/>']
seen = {}
for a in apps:
    for c in a["components"]:
        seen[c] = a["name"]
        L.append(f'  <item component={quoteattr("ComponentInfo{"+c+"}")} drawable="{slug(a["symbol"])}"/>')
L.append("</resources>")
D = ['<?xml version="1.0" encoding="utf-8"?>', "<resources>", "  <version>1</version>", '  <category title="All"/>']
D += [f'  <item drawable="{slug(a["symbol"])}"/>' for a in apps] + ["</resources>"]
for d in ("res/xml", "assets"):
    o = HERE / "build" / d; o.mkdir(parents=True, exist_ok=True)
    (o / "appfilter.xml").write_text("\n".join(L)); (o / "drawable.xml").write_text("\n".join(D))
print(len(seen), "components,", sum(bool(a["components"]) for a in apps), "of", len(apps), "apps linked")
