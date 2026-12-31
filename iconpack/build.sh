#!/usr/bin/env bash
# Builds and signs dist/<theme>-iconpack.apk for every theme in themes.py, or only for those given as arguments.
# Needs: python3 (see requirements.txt), a JDK, and on Debian/Ubuntu:
#   apt install aapt apksigner zipalign dalvik-exchange android-sdk-platform-23
# KEYSTORE / KEYSTORE_PASS choose the signing key. Updates only install over an
# older version signed with the SAME key, so keep it safe and never commit it.
# BUILD_NUMBER sets the version (1.0.N); the release workflow passes its run number.
set -euo pipefail
cd "$(dirname "$0")"
JAR=${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}
KEYSTORE=${KEYSTORE:-$HOME/neon-bubbles.keystore}
: "${KEYSTORE_PASS:?set KEYSTORE_PASS}"; export KEYSTORE_PASS
BUILD_NUMBER=${BUILD_NUMBER:-0}
python3 check.py
mkdir -p ../dist
[ $# -gt 0 ] || set -- neon-bubbles paper-circles
[ -f "$KEYSTORE" ] || keytool -genkeypair -keystore "$KEYSTORE" -storepass:env KEYSTORE_PASS -alias neon \
  -keyalg RSA -keysize 2048 -validity 10950 -dname "CN=Neon Bubbles"
for THEME in "$@"; do
export THEME
echo "== $THEME"
rm -rf build; mkdir -p build/classes
python3 render.py
python3 appfilter.py
python3 themes.py
javac -nowarn -source 8 -target 8 -bootclasspath "$JAR" -d build/classes $(find java -name '*.java')
dalvik-exchange --dex --min-sdk-version=21 --output=build/classes.dex build/classes
aapt package -f -M build/AndroidManifest.xml -S build/res -A build/assets -I "$JAR" -0 arsc \
  --replace-version --version-code $((BUILD_NUMBER + 1)) --version-name "1.0.$BUILD_NUMBER" -F build/raw.apk
(cd build && aapt add raw.apk classes.dex >/dev/null)
zipalign -f 4 build/raw.apk build/aligned.apk
apksigner sign --ks "$KEYSTORE" --ks-pass env:KEYSTORE_PASS --min-sdk-version 21 \
  --out ../dist/$THEME-iconpack.apk build/aligned.apk
rm -f ../dist/*.idsig
apksigner verify --verbose --min-sdk-version 21 ../dist/$THEME-iconpack.apk | grep -E "Verifie[sd]"
done
