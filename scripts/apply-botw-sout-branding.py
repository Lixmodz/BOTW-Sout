#!/usr/bin/env python3
"""Apply BOTW-Sout's app identity to the pinned upstream Android project."""
from pathlib import Path

gradle = Path("vendor/botw-recomp-android/android/botwrecompandroid/app/build.gradle.kts")
if not gradle.is_file():
    raise SystemExit(f"Missing upstream Gradle file: {gradle}")

text = gradle.read_text(encoding="utf-8")
replacements = [
    ('applicationId = "com.botwrecomp.android"', 'applicationId = "com.lixmodz.botwsout"', 2),
    ('manifestPlaceholders["appLabel"] = "BOTWRecompAndroid"', 'manifestPlaceholders["appLabel"] = "BOTW-Sout"', 1),
    ("versionCode = 65", "versionCode = 1", 1),
    ('versionName = "0.7.1-beta"', 'versionName = "1.1"', 1),
]
for old, new, expected in replacements:
    count = text.count(old)
    if count != expected:
        raise SystemExit(f"Upstream changed: expected {expected} occurrence(s) of {old!r}, found {count}")
    text = text.replace(old, new)

gradle.write_text(text, encoding="utf-8")
print("Applied BOTW-Sout package ID, app label and version 1.1.")

# Use the player's supplied BOTW artwork for the Android launcher icon and Launcher 2 backdrop.
from shutil import copyfile
art = Path("assets/botw-sout-user-art.jpg")
if not art.is_file():
    raise SystemExit(f"Missing supplied BOTW-Sout artwork: {art}")
res = Path("vendor/botw-recomp-android/android/botwrecompandroid/app/src/main/res")
icon_dir = res / "mipmap-nodpi"
bg_dir = res / "drawable-nodpi"
icon_dir.mkdir(parents=True, exist_ok=True)
bg_dir.mkdir(parents=True, exist_ok=True)
copyfile(art, icon_dir / "ic_launcher.jpg")
# Keep a single Android drawable resource ID. Android treats PNG/JPG/WebP
# files with the same basename as the same resource (R.drawable.botw_sout_background).
for ext in (".png", ".webp", ".jpeg", ".gif"):
    duplicate = bg_dir / f"botw_sout_background{ext}"
    if duplicate.exists():
        duplicate.unlink()
copyfile(art, bg_dir / "botw_sout_background.jpg")
manifest = Path("vendor/botw-recomp-android/android/botwrecompandroid/app/src/main/AndroidManifest.xml")
manifest_text = manifest.read_text(encoding="utf-8")
manifest_text = manifest_text.replace('android:icon="@mipmap/ic_launcher"', 'android:icon="@mipmap/ic_launcher" android:roundIcon="@mipmap/ic_launcher"')
manifest.write_text(manifest_text, encoding="utf-8")
print("Applied supplied artwork as Android app icon and Launcher 2 background.")
