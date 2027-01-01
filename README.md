# Icon packs

Two looks for the same 168 Android app icons: **Neon Bubbles** and [**Paper Circles**](#paper-circles).

## Neon Bubbles

A matching neon theme for Android: wallpaper, keyboard background and icon pack.

<img src="wallpaper/neon-bubbles-wallpaper.png" width="220"> <img src="preview/icons.png" width="420">

| Part | File | Use it |
| --- | --- | --- |
| Wallpaper (1080 × 2400) | `wallpaper/neon-bubbles-wallpaper.png` | Set it from your gallery app |
| Keyboard background | `keyboard/neon-bubbles-swiftkey.png` | SwiftKey → Themes → Custom → Start → Add Image |
| Icon pack (168 icons) | [Download the latest APK](https://github.com/nkallergis/icon-packs/releases/latest) | Install, then choose it in your launcher's icon settings |

The icon pack needs a launcher that supports icon packs. It has no ads and no internet permission.

## Paper Circles

<img src="preview/paper-circles.png" width="420">

The same icons on discs of worn paper in teal, slate, red and sand. It is a separate app, so both packs can be
installed at the same time. Download `paper-circles-….apk` from the
[latest release](https://github.com/nkallergis/icon-packs/releases/latest).

## Add or change an icon

1. Open the **Neon Bubbles** app on the phone and tap **Copy list**. Each line reads `Name | package/activity`.
2. Add or edit an entry in `iconpack/apps.json`:

   ```json
   {"name": "My App", "symbol": "rocket", "color": "blue", "components": ["com.example/com.example.MainActivity"]}
   ```

   - `symbol` is a file in `iconpack/symbols/`. Copy new ones from [Lucide](https://lucide.dev), or draw a 24 × 24 line SVG. Use each symbol once.
   - `color` is the ring: `blue`, `deep`, `pink` or `purple`. The symbol gets the matching opposite colour.
     In Paper Circles the discs are teal, slate, red and sand, in that order.
   - One entry covers both packs. Their looks are in `iconpack/render.py` and `iconpack/paper.py`, and their names in
     `iconpack/themes.py`.
3. Push to `main`. GitHub Actions builds and publishes a new release.

To build on your own computer (Ubuntu or Debian):

```sh
pip install -r requirements.txt
sudo apt install default-jdk aapt apksigner zipalign dalvik-exchange android-sdk-platform-23
KEYSTORE=/path/to/neon-bubbles.keystore KEYSTORE_PASS=... iconpack/build.sh
```

Android only installs an update over an existing version if both are signed with the same key. Without the original key, uninstall the old version first. Never commit the key.

## Releases

Every change on `main` to the icons, wallpaper or keyboard background is checked, built, signed and published by
[a GitHub Actions workflow](.github/workflows/release.yml) as version `1.0.N`, where N is the workflow's run number.
Pull requests get a test build, signed with a throwaway key, under the run's artifacts.

Signing uses two repository secrets: `KEYSTORE_PASSWORD`, and `KEYSTORE_BASE64`, which is the keystore file encoded
with `base64`.

## Change the wallpaper or keyboard

Edit `layout.json` in either folder, then run `bubbles.py` (examples are at the top of that file).

## Credits

- Symbols: [Lucide](https://lucide.dev), ISC licence (`iconpack/symbols/LICENSE-lucide.txt`). `tv-remote.svg` is original.
- App component names were looked up in the [Arcticons](https://github.com/Arcticons-Team/Arcticons) and [Lawnicons](https://github.com/LawnchairLauncher/lawnicons) projects.
- No app logos are included. App names belong to their owners and only show which app an icon is for.
