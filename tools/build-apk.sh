#!/usr/bin/env bash
# Compila l'APK Android (WebView che carica il gioco offline).
# Requisiti (Ubuntu/WSL): sudo apt-get install -y default-jdk android-sdk-platform-23 aapt dalvik-exchange apksigner zipalign
# Chiave di firma: NON sta nel repository. Indicala con ENC_KS (percorso key.jks) e ENC_KS_PASS (password).
set -euo pipefail
cd "$(dirname "$0")/.."
: "${ENC_KS:?imposta ENC_KS=percorso/key.jks}"; : "${ENC_KS_PASS:?imposta ENC_KS_PASS}"
J=${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}
B=out/apk; rm -rf "$B"; mkdir -p "$B/obj" "$B/assets"
cp index.html splash.jpg peerjs.min.js "$B/assets/"; cp -r assets "$B/assets/assets"
javac -source 8 -target 8 -bootclasspath "$J" -classpath "$J" -d "$B/obj" android/src/it/encusen/game/MainActivity.java
dalvik-exchange --dex --output="$B/classes.dex" "$B/obj"
aapt package -f -M android/AndroidManifest.xml -S android/res -A "$B/assets" -I "$J" -F "$B/u.apk"
(cd "$B" && aapt add u.apk classes.dex >/dev/null)
zipalign -f 4 "$B/u.apk" "$B/a.apk"
apksigner sign --ks "$ENC_KS" --ks-pass "pass:$ENC_KS_PASS" --key-pass "pass:$ENC_KS_PASS" --out out/Age-of-Encusen.apk "$B/a.apk"
aapt dump badging out/Age-of-Encusen.apk | head -1
