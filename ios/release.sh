#!/bin/bash
# Archives the Xcode project Unity wrote to build/iOS and sends it to TestFlight.
#
#   HIGHLANDS_BUILD=2 build/unity.sh Highlands.EditorTools.Build.IOS
#   bash ios/release.sh --key AuthKey_XXXX.p8 --key-id XXXX --issuer xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
#
# The App Store Connect API key signs in to Xcode for automatic signing and the upload. Every upload needs a new
# build number, so bump HIGHLANDS_BUILD each time.
set -euo pipefail
cd "$(dirname "$0")/.."
while [ $# -gt 0 ]; do
  case $1 in
    --key) KEY=$2; shift 2 ;;
    --key-id) KID=$2; shift 2 ;;
    --issuer) ISS=$2; shift 2 ;;
    *) echo "unknown option $1"; exit 2 ;;
  esac
done
AUTH=(-allowProvisioningUpdates -authenticationKeyPath "$(cd "$(dirname "$KEY")" && pwd)/$(basename "$KEY")" -authenticationKeyID "$KID" -authenticationKeyIssuerID "$ISS")
ARCHIVE=build/ios-archive/SortThemHighlands.xcarchive
rm -rf "$ARCHIVE" build/ios-export
xcodebuild -project build/iOS/Unity-iPhone.xcodeproj -scheme Unity-iPhone -configuration Release -destination generic/platform=iOS \
  -archivePath "$ARCHIVE" "${AUTH[@]}" -quiet archive
echo "archived $(/usr/libexec/PlistBuddy -c 'Print :ApplicationProperties:CFBundleVersion' "$ARCHIVE/Info.plist")"
xcodebuild -exportArchive -archivePath "$ARCHIVE" -exportOptionsPlist ios/ExportOptions.plist -exportPath build/ios-export "${AUTH[@]}"
echo "uploaded: it shows in TestFlight once App Store Connect has processed it"
