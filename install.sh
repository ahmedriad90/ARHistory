#!/bin/sh
# ARHistory installer for Enigma2 (ipk images)
USER_REPO="ahmedriad90/ARHistory"
BASE="https://raw.githubusercontent.com/$USER_REPO/main"
set -e
# Only the first line of "version" is the version string (later lines may carry md5=).
VER=$(wget -qO- "$BASE/version" | head -1 | tr -d '\r ')
[ -n "$VER" ] || { echo "cannot read version"; exit 1; }
F="enigma2-plugin-extensions-arhistory_${VER}_all.ipk"
echo "Installing ARHistory $VER ..."
wget -qO "/tmp/$F" "$BASE/$F" || { rm -f "/tmp/$F"; echo "download failed: $BASE/$F"; exit 1; }
opkg install --force-reinstall --force-overwrite "/tmp/$F"
rm -f "/tmp/$F"
echo "ARHistory $VER installed. Restarting enigma2..."
sync; init 4; sleep 2; init 3
