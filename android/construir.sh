#!/bin/sh
# Empaqueta el juego como APK de Android: `npm run apk`. Deja android/build/eones-de-gloria.apk.
# Usa las herramientas de Ubuntu, porque la nube no llega a dl.google.com, de donde baja el SDK oficial:
#   apt-get install android-sdk-platform-23 aapt apksigner zipalign dalvik-exchange
# shortcut: sin Gradle ni Capacitor, compilado contra Android 6; pasar a Capacitor cuando haga falta algo nativo (compras, avisos) o publicar en la tienda.
set -e
cd "$(dirname "$0")/.."
SDK=/usr/lib/android-sdk/platforms/android-23/android.jar
B=android/build
npm run build
rm -rf $B && mkdir -p $B/clases
aapt package -f -M android/AndroidManifest.xml -S android/res -A dist -I $SDK -F $B/sin-firmar.apk
javac --release 8 -Xlint:-options -cp $SDK -d $B/clases android/src/com/eonesdegloria/Juego.java
dalvik-exchange --dex --output=$B/classes.dex $B/clases
(cd $B && aapt add sin-firmar.apk classes.dex >/dev/null)
zipalign -f 4 $B/sin-firmar.apk $B/alineado.apk
# Clave de pruebas, guardada en el repositorio para que cada APK nueva se instale encima de la anterior sin perder la partida. No sirve para publicar.
apksigner sign --ks android/pruebas.keystore --ks-pass pass:android --out $B/eones-de-gloria.apk $B/alineado.apk
rm $B/sin-firmar.apk $B/alineado.apk
apksigner verify $B/eones-de-gloria.apk
ls -lh $B/eones-de-gloria.apk
