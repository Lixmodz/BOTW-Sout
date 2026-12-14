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
    ('versionName = "0.7.1-beta"', 'versionName = "0.1.0-alpha"', 1),
]
for old, new, expected in replacements:
    count = text.count(old)
    if count != expected:
        raise SystemExit(f"Upstream changed: expected {expected} occurrence(s) of {old!r}, found {count}")
    text = text.replace(old, new)

gradle.write_text(text, encoding="utf-8")
print("Applied BOTW-Sout package ID, app label and alpha version.")
