"""The themes, each built as its own app from the same apps.json. THEME picks one."""
import os
THEMES = {
    "neon-bubbles": dict(label="Neon Bubbles", package="com.neonbubbles.iconpack",
                         accent="19D3FF", soft="FF8AD0", background="04030A", preview="icons.png"),
    "paper-circles": dict(label="Paper Circles", package="io.github.nkallergis.papercircles",
                          accent="D27E13", soft="C9B798", background="0E1118", preview="paper-circles.png"),
}
NAME = os.environ.get("THEME", "neon-bubbles")
THEME = THEMES[NAME]

def write_app_files(here):
    """The manifest and the texts and colours of the app itself."""
    m = (here / "AndroidManifest.xml").read_text()
    (here / "build/AndroidManifest.xml").write_text(m.replace("PACKAGE", THEME["package"]))
    (here / "build/res/values").mkdir(parents=True, exist_ok=True)
    (here / "build/res/values/theme.xml").write_text(
        f'<resources><string name="app_name">{THEME["label"]}</string>'
        + "".join(f'<color name="{c}">#{THEME[c]}</color>' for c in ("accent", "soft", "background")) + "</resources>")

if __name__ == "__main__":
    from pathlib import Path
    write_app_files(Path(__file__).parent)
