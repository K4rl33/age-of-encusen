#!/usr/bin/env bash
# Compila l'app "guscio" Android (target API 36): APK firmato per gli amici e AAB firmato per il Play Store.
# Uso: ENC_KS=.../key.jks ENC_KS_PASS=... bash tools/build-play.sh [stabile|beta|alpha]
#  stabile -> it.encusen.game, carica https://k4rl33.github.io/age-of-encusen/
#  beta    -> it.encusen.game.beta  (/beta/),  alpha -> it.encusen.game.alpha (/alpha/)  (solo APK di prova)
# Requisiti (WSL): openjdk-17, ~/android-sdk con platforms;android-36 e build-tools;36.1.0, ~/android-sdk/bundletool.jar
set -euo pipefail
cd "$(dirname "$0")/.."
: "${ENC_KS:?imposta ENC_KS=percorso/key.jks}"; : "${ENC_KS_PASS:?imposta ENC_KS_PASS}"
CH=${1:-stabile}; SDK=${ANDROID_SDK:-$HOME/android-sdk}; BT=$SDK/build-tools/36.1.0; J=$SDK/platforms/android-36/android.jar
export JAVA_HOME=${JAVA_HOME:-/usr/lib/jvm/java-17-openjdk-amd64}; export PATH=$JAVA_HOME/bin:$PATH
case $CH in stabile) SRC=.; PKG=it.encusen.game; LBL=Encusen;; beta) SRC=beta; PKG=it.encusen.game.beta; LBL="Encusen β";; alpha) SRC=alpha; PKG=it.encusen.game.alpha; LBL="Encusen α";; *) echo "canale?"; exit 1;; esac
B=out/play-$CH; rm -rf "$B"; mkdir -p "$B/obj" "$B/dex" "$B/assets" "$B/base"
# file di riserva (offline al primo avvio): copia del canale
cp "$SRC/index.html" splash.jpg peerjs.min.js android/guscio-mig.html android/guscio-unisci.js "$B/assets/"; cp -r "$SRC/assets" "$B/assets/assets"
[ -f "$SRC/online.js" ] && cp "$SRC/online.js" "$B/assets/" || true
sed -e "s/package=\"it.encusen.game\"/package=\"$PKG\"/" -e "s/android:label=\"Encusen\"/android:label=\"$LBL\"/g" android/AndroidManifest.xml > "$B/AndroidManifest.xml"
"$BT/aapt2" compile --dir android/res -o "$B/res.zip"
javac -nowarn -source 8 -target 8 -bootclasspath "$J" -classpath "$J" -d "$B/obj" android/src/it/encusen/game/MainActivity.java 2>&1 | grep -v "^warning\|^Note\|^1 warning" || true
"$BT/d8" --release --min-api 24 --lib "$J" --output "$B/dex" $(find "$B/obj" -name '*.class')
# APK
"$BT/aapt2" link -I "$J" --manifest "$B/AndroidManifest.xml" -A "$B/assets" -o "$B/u.apk" "$B/res.zip"
(cd "$B/dex" && zip -q ../u.apk classes.dex)
"$BT/zipalign" -p -f 4 "$B/u.apk" "$B/a.apk"
OUT=out/Encusen-$CH; "$BT/apksigner" sign --ks "$ENC_KS" --ks-pass "pass:$ENC_KS_PASS" --key-pass "pass:$ENC_KS_PASS" --out "$OUT.apk" "$B/a.apk"
"$BT/aapt2" dump badging "$OUT.apk" | head -3
# AAB (solo per lo store)
if [ "$CH" = stabile ]; then
 "$BT/aapt2" link --proto-format -I "$J" --manifest "$B/AndroidManifest.xml" -A "$B/assets" -o "$B/p.zip" "$B/res.zip"
 (cd "$B/base" && unzip -q ../p.zip && mkdir manifest dex && mv AndroidManifest.xml manifest/ && cp ../dex/classes.dex dex/ && zip -q -r ../base.zip .)
 rm -f "$OUT.aab"; java -jar "$SDK/bundletool.jar" build-bundle --modules="$B/base.zip" --output="$OUT.aab"
 AL=$(keytool -list -keystore "$ENC_KS" -storepass "$ENC_KS_PASS" 2>/dev/null | awk -F, '/PrivateKeyEntry/{print $1;exit}')
 jarsigner -sigalg SHA256withRSA -digestalg SHA-256 -keystore "$ENC_KS" -storepass "$ENC_KS_PASS" -keypass "$ENC_KS_PASS" "$OUT.aab" "$AL" >/dev/null
 jarsigner -verify "$OUT.aab" | tail -1; ls -la "$OUT.aab"
fi
ls -la "$OUT.apk"
