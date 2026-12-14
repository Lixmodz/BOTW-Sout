#!/usr/bin/env python3
"""Keep only the native BOTW Mobile UI v2 launcher; it owns Play, Settings and Game Files."""
from pathlib import Path
import xml.etree.ElementTree as ET

base = Path("vendor/botw-recomp-android/android/botwrecompandroid/app/src/main")
manifest = base / "AndroidManifest.xml"
native_java = base / "java/com/botwrecompandroid/BOTWRecompAndroidActivity.java"
wrapper_java = base / "java/com/botwrecompandroid/BOTWSoutLauncherActivity.java"
ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
A = "{http://schemas.android.com/apk/res/android}"

tree = ET.parse(manifest)
root = tree.getroot()
app = root.find("application")
native = next((x for x in app.findall("activity")
               if x.get(A + "name") == ".BOTWRecompAndroidActivity"), None)
if native is None:
    raise SystemExit("Upstream BOTWRecompAndroidActivity missing")

# Launcher 2 is the engine's BOTW Mobile UI v2.1: Play, Settings and Game Files.
# Make it the only Android entry point; remove the temporary outer Jugar-only wrapper.
for activity in list(app.findall("activity")):
    name = activity.get(A + "name", "")
    for intent in list(activity.findall("intent-filter")):
        actions = [x.get(A + "name") for x in intent.findall("action")]
        cats = [x.get(A + "name") for x in intent.findall("category")]
        if "android.intent.action.MAIN" in actions and "android.intent.category.LAUNCHER" in cats:
            activity.remove(intent)
    if name == ".BOTWSoutLauncherActivity":
        app.remove(activity)

native.set(A + "exported", "true")
native.set(A + "screenOrientation", "portrait")
flt = ET.SubElement(native, "intent-filter")
ET.SubElement(flt, "action", {A + "name": "android.intent.action.MAIN"})
ET.SubElement(flt, "category", {A + "name": "android.intent.category.LAUNCHER"})

orient = next((x for x in app.findall("meta-data")
               if x.get(A + "name") == "SDL_ENV.SDL_ORIENTATIONS"), None)
if orient is None:
    orient = ET.SubElement(app, "meta-data", {A + "name": "SDL_ENV.SDL_ORIENTATIONS"})
orient.set(A + "value", "Portrait LandscapeLeft LandscapeRight")
tree.write(manifest, encoding="utf-8", xml_declaration=True)
if wrapper_java.exists():
    wrapper_java.unlink()

native_text = native_java.read_text(encoding="utf-8")
native_anchor = '            setenv("LARECOMP_LAST_EXIT", lastExit());\n            setenv("LARECOMP_BOOT_STATE", bootState());'
native_replacement = native_anchor + """
            // BOTW-Sout: Spanish menus and direct native game code.
            setenv("LARECOMP_HOST_LANG", "es");
            setenv("LARECOMP_NATIVE", "1");
            setenv("LARECOMP_NO_UPDATE_CHECK", "1");
            setenv("LARECOMP_NO_BANNER", "1");
            File diagnosticLog = new File(getExternalFilesDir(null), "botw-sout-runtime.log");
            setenv("LARECOMP_LOG_FILE", diagnosticLog.getAbsolutePath());"""
if native_anchor not in native_text:
    raise SystemExit("Upstream startup environment insertion point changed; refusing unsafe patch")
if 'setenv("LARECOMP_NATIVE", "1");' not in native_text:
    native_text = native_text.replace(native_anchor, native_replacement, 1)

game_running_anchor = """        if (a == null) return;
        if (on) GameKeepAlive.ensure(a);
        else GameKeepAlive.stop(a);"""
game_running_replacement = """        if (a == null) return;
        // Launcher 2 stays portrait; gameplay uses landscape.
        a.runOnUiThread(() -> a.setRequestedOrientation(on
                ? android.content.pm.ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
                : android.content.pm.ActivityInfo.SCREEN_ORIENTATION_PORTRAIT));
        if (on) GameKeepAlive.ensure(a);
        else GameKeepAlive.stop(a);"""
if game_running_anchor in native_text:
    native_text = native_text.replace(game_running_anchor, game_running_replacement, 1)
elif "SCREEN_ORIENTATION_SENSOR_LANDSCAPE" not in native_text:
    raise SystemExit("Upstream gameRunning orientation hook changed; refusing unsafe patch")
native_java.write_text(native_text, encoding="utf-8")

launcher_cpp = Path("vendor/botw-recomp-android/runtime/ui/launcher.mm")
launcher_text = launcher_cpp.read_text(encoding="utf-8")
focus_old = '        if (focus && v == cur) ImGui::SetFocusID(ImGui::GetItemID(), ImGui::GetCurrentWindow());'
focus_new = '        if (focus && v == cur) { ImGuiID id = ImGui::GetItemID(); if (id != 0) ImGui::SetFocusID(id, ImGui::GetCurrentWindow()); }'
if focus_old in launcher_text:
    launcher_text = launcher_text.replace(focus_old, focus_new, 1)
elif focus_new not in launcher_text:
    raise SystemExit("Expected ImGui focus call changed upstream; refusing unsafe patch")
launcher_cpp.write_text(launcher_text, encoding="utf-8")
print("Launcher 2 is now the only app entry point: Play, Settings and Game Files; portrait setup, landscape gameplay.")
