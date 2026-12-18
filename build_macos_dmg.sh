#!/bin/bash
#
# Build "GST Billing.app" and a drag-and-drop installer DMG for macOS.
#
# Usage:  ./build_macos_dmg.sh
#
# Output: dist/GST Billing.dmg
#
set -euo pipefail

cd "$(dirname "$0")"

APP_NAME="GST Billing"
BUNDLE_ID="com.gstbilling.app"
VENV=".build-venv"

if [ ! -x "$VENV/bin/python" ]; then
    echo "Creating build virtual environment..."
    python3 -m venv "$VENV"
fi

# shellcheck disable=SC1091
source "$VENV/bin/activate"

echo "Installing build dependencies..."
python -m pip install --upgrade pip >/dev/null
python -m pip install -r requirements.txt pyinstaller >/dev/null

echo "Generating app icon..."
python build/make_icon.py

echo "Building the .app bundle..."
rm -rf dist build/pyinstaller-work
python -m PyInstaller \
    --noconfirm --clean \
    --windowed \
    --name "$APP_NAME" \
    --osx-bundle-identifier "$BUNDLE_ID" \
    --icon "$(pwd)/build/AppIcon.icns" \
    --collect-all customtkinter \
    --hidden-import PIL._tkinter_finder \
    --distpath dist \
    --workpath build/pyinstaller-work \
    --specpath build \
    main.py

# Ad-hoc signature: lets the app run locally without developer tools.
echo "Setting bundle metadata..."
PLIST="dist/$APP_NAME.app/Contents/Info.plist"
/usr/libexec/PlistBuddy -c "Set :CFBundleShortVersionString 1.0.0" "$PLIST" 2>/dev/null || \
    /usr/libexec/PlistBuddy -c "Add :CFBundleShortVersionString string 1.0.0" "$PLIST"
/usr/libexec/PlistBuddy -c "Set :CFBundleVersion 1.0.0" "$PLIST" 2>/dev/null || \
    /usr/libexec/PlistBuddy -c "Add :CFBundleVersion string 1.0.0" "$PLIST"
/usr/libexec/PlistBuddy -c "Set :LSApplicationCategoryType public.app-category.business" "$PLIST" 2>/dev/null || \
    /usr/libexec/PlistBuddy -c "Add :LSApplicationCategoryType string public.app-category.business" "$PLIST"

echo "Signing the app (ad-hoc)..."
xattr -cr "dist/$APP_NAME.app" || true
codesign --force --deep --sign - "dist/$APP_NAME.app"

echo "Preparing the DMG contents..."
rm -rf dist/dmg-staging
mkdir -p dist/dmg-staging
cp -R "dist/$APP_NAME.app" "dist/dmg-staging/"
ln -s /Applications "dist/dmg-staging/Applications"

cat > "dist/dmg-staging/Read Me.txt" <<'TXT'
GST Billing for macOS
=====================

Install
-------
1. Drag "GST Billing" onto the Applications folder shortcut.
2. Open "GST Billing" from Applications.

If macOS blocks the first launch
--------------------------------
Right-click (or Control-click) the app, choose "Open", then click "Open".
This is only needed because this app is not signed with a paid Apple
Developer certificate.

Where is my data?
-----------------
Database:
  ~/Library/Application Support/GST Billing/gst_database.db

PDF invoices:
  ~/Desktop/Invoices

Uninstalling the app does not delete your data. To remove everything,
also delete the "GST Billing" folder in Application Support.
TXT

echo "Creating the DMG..."
rm -f "dist/$APP_NAME.dmg"
hdiutil create \
    -volname "$APP_NAME" \
    -srcfolder dist/dmg-staging \
    -ov -format UDZO \
    "dist/$APP_NAME.dmg" >/dev/null

echo
echo "Done!"
echo "  App: dist/$APP_NAME.app"
echo "  DMG: dist/$APP_NAME.dmg"
