#!/usr/bin/env python3
"""Apply the BOTW-Sout Zelda-fantasy touch controls and performance overlay."""
from pathlib import Path

ROOT = Path("vendor/botw-recomp-android/runtime/ui")

def patch(path, old, new, label):
    p = ROOT / path
    s = p.read_text(encoding="utf-8")
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one {label} anchor, found {count}; upstream changed, refusing partial patch")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

touch = ROOT / "touch_controls.mm"
s = touch.read_text(encoding="utf-8")
anchor = "typedef struct { float x, y, r; int bit; const char *label; bool rect; float w, h; int k; } Ctl;\n"
helper = r"""
// BOTW-Sout: two fantasy silhouettes, selected by the active touch layout.
// Classic layout = Hylian shield; action-icon layout = Sheikah rune diamond.
// These are real geometry changes, not recoloring of the upstream circles.
static void zelda_touch_gem(ImDrawList *dl, ImVec2 c, float r, ImU32 fill, ImU32 edge, bool sheikah) {
    ImVec2 p[8];
    if (sheikah) {
        p[0]=ImVec2(c.x-r*0.68f,c.y-r*0.92f); p[1]=ImVec2(c.x+r*0.68f,c.y-r*0.92f);
        p[2]=ImVec2(c.x+r*0.98f,c.y-r*0.18f); p[3]=ImVec2(c.x+r*0.72f,c.y+r*0.62f);
        p[4]=ImVec2(c.x,c.y+r); p[5]=ImVec2(c.x-r*0.72f,c.y+r*0.62f);
        p[6]=ImVec2(c.x-r*0.98f,c.y-r*0.18f); p[7]=ImVec2(c.x-r*0.68f,c.y-r*0.92f);
    } else {
        p[0]=ImVec2(c.x-r*0.78f,c.y-r*0.86f); p[1]=ImVec2(c.x+r*0.78f,c.y-r*0.86f);
        p[2]=ImVec2(c.x+r*0.88f,c.y-r*0.12f); p[3]=ImVec2(c.x+r*0.68f,c.y+r*0.48f);
        p[4]=ImVec2(c.x,c.y+r); p[5]=ImVec2(c.x-r*0.68f,c.y+r*0.48f);
        p[6]=ImVec2(c.x-r*0.88f,c.y-r*0.12f); p[7]=ImVec2(c.x-r*0.78f,c.y-r*0.86f);
    }
    dl->AddConvexPolyFilled(p, 7, fill);
    dl->AddPolyline(p, 8, edge, ImDrawFlags_Closed, fmaxf(1.5f, r*0.09f));
    // Small inner rune / crest.
    dl->AddLine(ImVec2(c.x,c.y-r*0.48f), ImVec2(c.x+r*0.30f,c.y-r*0.02f), edge, fmaxf(1.0f,r*0.055f));
    dl->AddLine(ImVec2(c.x+r*0.30f,c.y-r*0.02f), ImVec2(c.x,c.y+r*0.48f), edge, fmaxf(1.0f,r*0.055f));
    dl->AddLine(ImVec2(c.x,c.y+r*0.48f), ImVec2(c.x-r*0.30f,c.y-r*0.02f), edge, fmaxf(1.0f,r*0.055f));
    dl->AddLine(ImVec2(c.x-r*0.30f,c.y-r*0.02f), ImVec2(c.x,c.y-r*0.48f), edge, fmaxf(1.0f,r*0.055f));
}
static void zelda_touch_shoulder(ImDrawList *dl, ImVec2 a, ImVec2 b, ImU32 fill, ImU32 edge) {
    float cut = fminf((b.y-a.y)*0.22f, (b.x-a.x)*0.16f);
    ImVec2 p[8] = {ImVec2(a.x+cut,a.y),ImVec2(b.x-cut,a.y),ImVec2(b.x,a.y+cut),
        ImVec2(b.x,b.y-cut),ImVec2(b.x-cut,b.y),ImVec2(a.x+cut,b.y),
        ImVec2(a.x,b.y-cut),ImVec2(a.x,a.y+cut)};
    dl->AddConvexPolyFilled(p,8,fill);
    dl->AddPolyline(p,8,edge,ImDrawFlags_Closed,fmaxf(1.5f,cut*0.12f));
}
"""
if s.count(anchor) != 1:
    raise SystemExit("touch_controls.mm: Ctl helper anchor changed; refusing patch")
s = s.replace(anchor, anchor + helper, 1)

old = """        dl->AddCircleFilled(c, r, pressed >> k & 1 ? fill_on : fill, 40);
        if (!skin_image(dl, SKIN_BUTTON, a, b, line)) dl->AddCircle(c, r, line, 40, fmaxf(1, r * 0.04f));"""
new = """        zelda_touch_gem(dl, c, r, pressed >> k & 1 ? fill_on : fill, line, true);"""
if s.count(old) != 1: raise SystemExit("icon control geometry anchor changed")
s = s.replace(old, new, 1)

old = """            dl->AddRectFilled(a, b, f, 1.5f * u);
            if (bar || !skin_image(dl, SKIN_SHOULDER, a, b, l))
                dl->AddRect(a, b, l, 1.5f * u, 0, 0.3f * u);
        } else {
            dl->AddCircleFilled(ImVec2(c[i].x, c[i].y), c[i].r, f, 32);
            ImVec2 a(c[i].x - c[i].r, c[i].y - c[i].r), b(c[i].x + c[i].r, c[i].y + c[i].r);
            if (!skin_image(dl, SKIN_BUTTON, a, b, l))
                dl->AddCircle(ImVec2(c[i].x, c[i].y), c[i].r, l, 32, 0.3f * u);
        }"""
new = """            if (bar) {
                dl->AddRectFilled(a, b, f, 1.5f * u);
                dl->AddRect(a, b, l, 1.5f * u, 0, 0.3f * u);
            } else {
                zelda_touch_shoulder(dl, a, b, f, l);
            }
        } else {
            zelda_touch_gem(dl, ImVec2(c[i].x, c[i].y), c[i].r, f, l, false);
        }"""
if s.count(old) != 1: raise SystemExit("classic control geometry anchor changed")
s = s.replace(old, new, 1)
stick_old = """        dl->AddCircleFilled(ImVec2(cx, cy), R, fill, 48);
        if (!skin_image(dl, SKIN_STICK, ImVec2(cx - R, cy - R), ImVec2(cx + R, cy + R), line))
            dl->AddCircle(ImVec2(cx, cy), R, line, 48, 0.3f * u);
        float kr = R * 0.45f;
        ImU32 knob = IM_COL32(255, 255, 255, (int)(on ? 120 * op : 70 * alpha));
        if (!skin_image(dl, SKIN_KNOB, ImVec2(kx - kr, ky - kr), ImVec2(kx + kr, ky + kr), knob))
            dl->AddCircleFilled(ImVec2(kx, ky), kr, on ? fill_on : IM_COL32(20, 30, 33, (int)(70 * alpha)), 32);"""
stick_new = """        // BOTW-Sout: luminous dual-ring joystick with four directional rune marks.
        ImU32 halo = IM_COL32(47, 190, 238, (int)(on ? 235 * op : 190 * alpha));
        ImU32 inner = IM_COL32(13, 34, 54, (int)(205 * alpha));
        dl->AddCircleFilled(ImVec2(cx, cy), R, inner, 64);
        dl->AddCircle(ImVec2(cx, cy), R * 0.98f, halo, 64, fmaxf(2.0f, R * 0.055f));
        dl->AddCircle(ImVec2(cx, cy), R * 0.79f, IM_COL32(54, 157, 205, (int)(205 * alpha)), 64, fmaxf(1.5f, R * 0.025f));
        for (int d = 0; d < 4; ++d) {
            float a = d * 1.57079632679f - 1.57079632679f;
            ImVec2 tip(cx + cosf(a) * R * 0.91f, cy + sinf(a) * R * 0.91f);
            ImVec2 l(cx + cosf(a + 2.55f) * R * 0.75f, cy + sinf(a + 2.55f) * R * 0.75f);
            ImVec2 rr(cx + cosf(a - 2.55f) * R * 0.75f, cy + sinf(a - 2.55f) * R * 0.75f);
            dl->AddTriangleFilled(tip, l, rr, halo);
        }
        float kr = R * 0.43f;
        ImU32 knob = IM_COL32(10, 28, 47, (int)(on ? 245 * op : 220 * alpha));
        dl->AddCircleFilled(ImVec2(kx, ky), kr, knob, 48);
        dl->AddCircle(ImVec2(kx, ky), kr, IM_COL32(91, 218, 250, (int)(235 * alpha)), 48, fmaxf(2.0f, kr * 0.09f));
        dl->AddCircle(ImVec2(kx, ky), kr * 0.68f, IM_COL32(45, 133, 184, (int)(220 * alpha)), 40, fmaxf(1.0f, kr * 0.035f));
        zelda_touch_gem(dl, ImVec2(kx, ky), kr * 0.35f, IM_COL32(8, 54, 83, (int)(235 * alpha)), halo, icons_on);"""

# Use one shared luminous navy/cyan/gold material palette for both control layouts.
old = '        if (k == I_MENU) { sheikah_eye(dl, c, r, IM_COL32(66, 215, 245, (int)(200 * alpha))); continue; }'
new = '        if (k == I_MENU) { zelda_touch_gem(dl, c, r * 0.58f, IM_COL32(8, 35, 55, (int)(235 * alpha)), cyan, true); continue; }'
if s.count(old) != 1: raise SystemExit("icon menu glyph anchor changed")
s = s.replace(old, new, 1)
old = '''            ImU32 red = IM_COL32(240, 90, 80, (int)(235 * alpha));
            dl->AddLine(ImVec2(x - t, y - t), ImVec2(x + t, y + t), red, w);
            dl->AddLine(ImVec2(x - t, y + t), ImVec2(x + t, y - t), red, w);'''
new = '''            ImU32 ice = IM_COL32(135, 231, 255, (int)(245 * alpha));
            dl->AddLine(ImVec2(x - t, y - t), ImVec2(x + t, y + t), ice, w);
            dl->AddLine(ImVec2(x - t, y + t), ImVec2(x + t, y - t), ice, w);
            dl->AddCircle(c, r * 0.82f, cyan, 40, fmaxf(1.5f, r * 0.045f));'''
if s.count(old) != 1: raise SystemExit("cancel glyph palette anchor changed")
s = s.replace(old, new, 1)
old = '    ImU32 fill = IM_COL32(20, 30, 33, (int)(40 * alpha)), fill_on = IM_COL32(45, 205, 235, (int)(120 * op));\n    ImU32 line = IM_COL32(255, 255, 255, (int)(110 * alpha)), text = IM_COL32(240, 235, 219, (int)(200 * alpha));'
new = '''    ImU32 fill = IM_COL32(8, 27, 45, (int)(190 * alpha)), fill_on = IM_COL32(31, 173, 222, (int)(225 * op));
    ImU32 line = IM_COL32(76, 211, 247, (int)(235 * alpha)), text = IM_COL32(232, 247, 249, (int)(235 * alpha));'''
if s.count(old) != 1: raise SystemExit("touch palette anchor changed")
s = s.replace(old, new, 1)
old = '        if (c[i].bit == C_MENU) {\n            sheikah_eye(dl, ImVec2(c[i].x, c[i].y), c[i].r, IM_COL32(66, 215, 245, (int)(200 * alpha)));'
new = '        if (c[i].bit == C_MENU) {\n            zelda_touch_gem(dl, ImVec2(c[i].x, c[i].y), c[i].r * 0.58f, IM_COL32(8, 35, 55, (int)(235 * alpha)), line, false);'
if s.count(old) != 1: raise SystemExit("classic menu glyph anchor changed")
s = s.replace(old, new, 1)

touch.write_text(s, encoding="utf-8")

perf = ROOT / "perf_overlay.mm"
s = perf.read_text(encoding="utf-8")
# Keep the monitor focused: only game FPS and battery temperature. The overlay is always the compact Zelda panel.
old = "    int items = g_settings.overlay_items;"
new = "    int items = OVERLAY_FPS | OVERLAY_BATTERY;  // BOTW-Sout: only FPS and battery temperature"
if s.count(old) != 1: raise SystemExit("perf items anchor changed")
s = s.replace(old, new, 1)
old = "    bool detail = g_settings.overlay_style == 0, only_fps = g_settings.overlay_style == 2;"
new = "    bool detail = false, only_fps = false;  // BOTW-Sout: fixed two-reading Zelda monitor"
if s.count(old) != 1: raise SystemExit("perf style anchor changed")
s = s.replace(old, new, 1)
# Hide frame time, 1% low, RAM and SoC; retain FPS and battery temperature.
old = "    const int cbit[6] = {OVERLAY_FPS, OVERLAY_FPS, OVERLAY_LOW1, OVERLAY_MEMORY, OVERLAY_BATTERY, OVERLAY_BATTERY};"
new = "    const int cbit[6] = {OVERLAY_FPS, 0, 0, 0, 0, OVERLAY_BATTERY};"
if s.count(old) != 1: raise SystemExit("perf compact item map changed")
s = s.replace(old, new, 1)
old = '    const char *widest[6] = {gen ? "88.8 > 88.8 FPS" : "88.8 FPS", "888.8 ms", "1% LOW 88.8", "RAM 8888 MB", "SoC 88.8\\xc2\\xb0",\n                             "BAT 88.8\\xc2\\xb0"};'
new = '    const char *widest[6] = {gen ? "88.8 > 88.8 FPS" : "88.8 FPS", "", "", "", "", "BAT 88.8\\xc2\\xb0"};'
if s.count(old) != 1: raise SystemExit("perf widest labels changed")
s = s.replace(old, new, 1)
old = '    snprintf(cs[4], sizeof cs[4], "SoC %s\\xc2\\xb0", number(a, soc));'
new = '    cs[4][0] = 0;'
if s.count(old) != 1: raise SystemExit("perf SoC label changed")
s = s.replace(old, new, 1)
old = '    bg_rect(0, 0, W, H, only_fps ? 8 : 10, 0xE6101829);\n    if (!only_fps) bg_rect(0, 8, 3, H - 8, 2, 0xFF50DBEB);'
new = '''    // BOTW-Sout fantasy HUD: deep forest panel, double Hylian-gold frame and rune corner marks.
    bool hylian_palette = g_settings.overlay_fps_color;
    ImU32 panel = hylian_palette ? 0xF20A2118 : 0xF2111B2B;
    ImU32 frame = hylian_palette ? IM_COL32(225,184,83,(int)(245*alpha)) : IM_COL32(67,194,218,(int)(245*alpha));
    ImU32 inset = hylian_palette ? IM_COL32(95,151,104,(int)(190*alpha)) : IM_COL32(65,123,164,(int)(190*alpha));
    ImU32 rune_col = hylian_palette ? IM_COL32(244,205,112,(int)(230*alpha)) : IM_COL32(112,225,246,(int)(230*alpha));
    bg_rect(0, 0, W, H, 7, panel);
    dl->AddRect(ImVec2(o.x+1*u,o.y+1*u), ImVec2(o.x+(W-1)*u,o.y+(H-1)*u), frame, 7*u, ImDrawFlags_RoundCornersAll, 1.8f*u);
    dl->AddRect(ImVec2(o.x+5*u,o.y+5*u), ImVec2(o.x+(W-5)*u,o.y+(H-5)*u), inset, 5*u, ImDrawFlags_RoundCornersAll, 0.8f*u);
    float rune = 3.0f*u;
    dl->AddLine(ImVec2(o.x+9*u,o.y+9*u), ImVec2(o.x+9*u+rune,o.y+9*u+rune), rune_col, 1.2f*u);
    dl->AddLine(ImVec2(o.x+W*u-9*u,o.y+9*u), ImVec2(o.x+W*u-9*u-rune,o.y+9*u+rune), rune_col, 1.2f*u);
    if (!only_fps) bg_rect(0, 8, 3, H - 8, 2, hylian_palette ? 0xFFE2B85C : 0xFF50DBEB);'''
if s.count(old) != 1: raise SystemExit("perf panel drawing anchor changed")
s = s.replace(old, new, 1)
old = '    uint32_t fcol = fps_color(fps, 0xFF6DE6EF);'
new = '    uint32_t fcol = fps_color(fps, g_settings.overlay_fps_color ? 0xFFFFD56A : 0xFF6DE6EF);'
if s.count(old) != 1: raise SystemExit("perf FPS color anchor changed")
s = s.replace(old, new, 1)
perf.write_text(s, encoding="utf-8")

# Trim the Android in-game settings to the requested pages and force Spanish (Latin America).
menu = ROOT / "menu.mm"
m = menu.read_text(encoding="utf-8")
old_order = "static const int order[] = {0, 1, 8, 10, 11, 12, 9};  // Video, Audio, Controls, Mods (runtime/mods.c), Multiplayer, Cheats, Quit"
new_order = "static const int order[] = {8, 0, 9};  // BOTW-Sout: Controls, Video, Quit"
if m.count(old_order) != 1:
    raise SystemExit("menu.mm: Android tab order changed; refusing partial settings patch")
m = m.replace(old_order, new_order, 1)
lang_block = """    opt_section("System language");
    {
        // what the game is told the console's language is: its text follows this (runtime/settings.c)
        char autol[96];
        snprintf(autol, sizeof autol, tr("Auto (%s)"), tr(settings_language_name()));
        const char *names[N_LANGUAGES];
        names[0] = autol;
        for (int i = 1; i < N_LANGUAGES; i++) names[i] = g_language_names[i];
        if (opt_choice("Language", &g_settings.language, names, N_LANGUAGES, 0,
                       "The game's text language, as its own system setting, and the app's menus' too (Auto: the phone's). "
                       "The game's text changes when the game restarts (Quit -> Title screen, then Play); the menus when "
                       "the app starts again."))
            settings_save();
    }
"""
if m.count(lang_block) != 1:
    raise SystemExit("menu.mm: language selector block changed; refusing partial patch")
m = m.replace(lang_block, "", 1)
needle = "    int nfp_state = nfp_reader_state();"
replacement = """    // BOTW-Sout: lock game text to Spanish (Latin America); no language picker in this build.
    if (g_settings.language != 13) { g_settings.language = 13; settings_save(); }
    int nfp_state = nfp_reader_state();"""
if m.count(needle) != 1:
    raise SystemExit("menu.mm: controls page language insertion point changed")
m = m.replace(needle, replacement, 1)
menu.write_text(m, encoding="utf-8")


# Keep the Android Controls page focused on Zelda touch appearance, per-button layout editing and sensitivity.
controls = ROOT / "controls_ui.mm"
c = controls.read_text(encoding="utf-8")
start = c.index("static void touch_layout_draw(void) {")
end = c.index("\n}\n#endif", start) + 2
new_touch = """static void touch_layout_draw(void) {
    opt_section("Zelda touch controls");
    bool can = touch_edit_available();
    const char *why = can ? "Select a button on the screen; use - and + to change that button's own size."
                          : "Start the game with touch controls enabled to edit button positions and individual sizes.";
    static const char *const styles[] = {"Hylian shield", "Sheikah rune"};
    int style = g_settings.touch_scheme == 1 ? 1 : 0;
    if (opt_choice("Control appearance", &style, styles, 2, 0,
                   "Hylian shield: shield-shaped buttons. Sheikah rune: geometric rune-shaped action buttons.")) {
        g_settings.touch_scheme = style;
        settings_save();
    }
    if (style == 1) {
        if (!can) opt_disable_next();
        if (opt_button("Edit Sheikah layout", why, "Edit")) touch_edit_begin_layout(1);
        if (!can) opt_disable_next();
        if (opt_button("Edit Hylian menu layout", "The shield-style controls used in game menus.", "Edit"))
            touch_edit_begin_layout(0);
    } else {
        if (!can) opt_disable_next();
        if (opt_button("Edit Hylian layout", why, "Edit")) touch_edit_begin_layout(0);
    }
    bool def = true;
    for (int i = 0; i < TOUCH_NCTL; i++) def &= g_settings.touch_pos[i][0] < 0;
    for (int i = 0; i < TOUCH_NCTL2; i++) def &= g_settings.touch_pos2[i][0] < 0;
    if (def) opt_disable_next();
    if (opt_button("Reset button layout", "Restores the default positions and individual button sizes.", "Reset"))
        ImGui::OpenPopup("##touch_reset");
    if (ui::confirm("##touch_reset", "Reset touch layout?", "Only touch button positions and sizes are reset.", "Reset") == 1)
        touch_layout_reset();
    pct_row("Overall button size", &g_settings.touch_scale, 60, 160, "Changes the general size; each button can also be resized separately.");
    float *sensitivity = (style == 1 && touch_cam_supported() && g_settings.touch_cam_direct)
                             ? &g_settings.touch_cam_sens : &g_settings.touch_drag_sens;
    if (!(*sensitivity > 0.1f)) *sensitivity = 1.0f;
    pct_row("Touch sensitivity", sensitivity, 25, 400, "How quickly the camera responds to finger movement.");
}"""
c = c[:start] + new_touch + c[end:]
old_draw = """#ifdef __ANDROID__
    controller_search_draw();
    if (!input_pad_present()) {
        touch_layout_draw();
        key_rows_draw();
        return;
    }
    const bool keys = false;  // (bindings: the controller's only)
#else
    const bool keys = true;
#endif"""
new_draw = """#ifdef __ANDROID__
    touch_layout_draw();
    return;
    const bool keys = false;  // Keep the shared binding code well-formed; unreachable on Android.
#else
    const bool keys = true;
#endif"""
if c.count(old_draw) != 1:
    raise SystemExit("controls_bindings_draw Android branch changed")
c = c.replace(old_draw, new_draw, 1)
controls.write_text(c, encoding="utf-8")

# Replace the Android Controls tab with the touch editor only.
mm = menu.read_text(encoding="utf-8")
tab_start = mm.index("static void tab_about(void) {")
tab_end = mm.index("\n}\n", tab_start) + 2
tab = """static void tab_about(void) {
    float scale = ImGui::GetFontSize() / 34;
    opt_begin("##controls", scale);
    opt_page("Controls", "Zelda touch controls: appearance, button size and sensitivity.");
    controls_bindings_draw(scale);
    opt_end();
}"""
mm = mm[:tab_start] + tab + mm[tab_end:]

# Restrict the performance monitor settings to size, transparency and the two Zelda palettes.
overlay_start = mm.index("    static bool overlay_open;")
overlay_end_anchor = "    if (g_settings.show_fps) opt_indent(-1);"
overlay_end = mm.index(overlay_end_anchor, overlay_start) + len(overlay_end_anchor)
overlay_ui = """    static bool overlay_open;
    if (g_settings.show_fps) {
        opt_indent(1);
        if (opt_action("Zelda HUD settings", overlay_open ? "Hide" : "Show",
                       "Change the Zelda monitor size, transparency and color palette."))
            overlay_open = !overlay_open;
    }
    if (g_settings.show_fps && overlay_open) {
        if (g_settings.overlay_scale < 40 || g_settings.overlay_scale > 150) g_settings.overlay_scale = 75;
        if (g_settings.overlay_opacity < 20 || g_settings.overlay_opacity > 100) g_settings.overlay_opacity = 100;
        if (g_settings.overlay_bg < 0 || g_settings.overlay_bg > 100) g_settings.overlay_bg = 100;
        opt_int("HUD size", &g_settings.overlay_scale, 40, 150, 5, 75, "%d%%", "Adjusts the Zelda monitor size.");
        opt_int("HUD opacity", &g_settings.overlay_opacity, 20, 100, 5, 100, "%d%%", "Adjusts the transparency of the monitor.");
        opt_int("HUD background", &g_settings.overlay_bg, 0, 100, 10, 100, "%d%%", "Adjusts the panel transparency.");
        opt_toggle("Hylian gold / forest palette", &g_settings.overlay_fps_color, false,
                   "On: forest green and Hylian gold. Off: Sheikah blue and cyan.");
    }
    if (g_settings.show_fps) opt_indent(-1);"""
mm = mm[:overlay_start] + overlay_ui + mm[overlay_end:]
menu.write_text(mm, encoding="utf-8")

# Force Spanish (Latin America) even when an older settings file contains another language.
settings = Path("vendor/botw-recomp-android/runtime/settings.c")
st = settings.read_text(encoding="utf-8")
default_anchor = "Settings g_settings = {\n    .aspect = ASPECT_UNLOCKED,"
if st.count(default_anchor) != 1:
    raise SystemExit("settings.c: default settings initializer changed")
st = st.replace(default_anchor, "Settings g_settings = {\n    .language = 13,\n    .overlay_fps_color = true,\n    .aspect = ASPECT_UNLOCKED,", 1)
load_anchor = "    fclose(f);\n    if (!pad_gyro_axes_rev_key)"
if st.count(load_anchor) != 1:
    raise SystemExit("settings.c: settings_load completion anchor changed")
st = st.replace(load_anchor, "    fclose(f);\n#ifdef __ANDROID__\n    g_settings.language = 13;  // BOTW-Sout: force Spanish (Latin America)\n#endif\n    if (!pad_gyro_axes_rev_key)", 1)
settings.write_text(st, encoding="utf-8")

# Give Launcher 2 the reference palette: deep navy/forest glass, luminous Sheikah cyan and Hylian gold.
launcher = ROOT / "launcher.mm"
ls = launcher.read_text(encoding="utf-8")
style_old = """    ImGuiStyle &st = ImGui::GetStyle();
    st.Colors[ImGuiCol_Header] = ImVec4(0, 0, 0, 0);
    st.Colors[ImGuiCol_HeaderHovered] = ImVec4(1, 1, 1, 0.08f);
    st.Colors[ImGuiCol_HeaderActive] = ImVec4(1, 1, 1, 0.14f);
    st.Colors[ImGuiCol_NavCursor] = ImVec4(0.95f, 0.78f, 0.35f, 1);
    st.FrameRounding = st.WindowRounding = 10;"""
style_new = """    ImGuiStyle &st = ImGui::GetStyle();
    st.Colors[ImGuiCol_Text] = ImVec4(0.94f, 0.93f, 0.86f, 1.0f);
    st.Colors[ImGuiCol_TextDisabled] = ImVec4(0.55f, 0.66f, 0.72f, 1.0f);
    st.Colors[ImGuiCol_WindowBg] = ImVec4(0.025f, 0.055f, 0.085f, 0.96f);
    st.Colors[ImGuiCol_ChildBg] = ImVec4(0.025f, 0.075f, 0.12f, 0.78f);
    st.Colors[ImGuiCol_PopupBg] = ImVec4(0.035f, 0.075f, 0.11f, 0.98f);
    st.Colors[ImGuiCol_Border] = ImVec4(0.22f, 0.68f, 0.82f, 0.72f);
    st.Colors[ImGuiCol_FrameBg] = ImVec4(0.045f, 0.13f, 0.19f, 0.92f);
    st.Colors[ImGuiCol_FrameBgHovered] = ImVec4(0.06f, 0.27f, 0.37f, 0.96f);
    st.Colors[ImGuiCol_FrameBgActive] = ImVec4(0.08f, 0.36f, 0.48f, 1.0f);
    st.Colors[ImGuiCol_Button] = ImVec4(0.035f, 0.19f, 0.29f, 0.96f);
    st.Colors[ImGuiCol_ButtonHovered] = ImVec4(0.04f, 0.42f, 0.57f, 1.0f);
    st.Colors[ImGuiCol_ButtonActive] = ImVec4(0.08f, 0.55f, 0.69f, 1.0f);
    st.Colors[ImGuiCol_Header] = ImVec4(0.02f, 0.18f, 0.27f, 0.76f);
    st.Colors[ImGuiCol_HeaderHovered] = ImVec4(0.04f, 0.39f, 0.52f, 0.88f);
    st.Colors[ImGuiCol_HeaderActive] = ImVec4(0.08f, 0.48f, 0.61f, 0.96f);
    st.Colors[ImGuiCol_CheckMark] = ImVec4(0.25f, 0.86f, 1.0f, 1.0f);
    st.Colors[ImGuiCol_SliderGrab] = ImVec4(0.17f, 0.72f, 0.91f, 1.0f);
    st.Colors[ImGuiCol_SliderGrabActive] = ImVec4(0.44f, 0.89f, 1.0f, 1.0f);
    st.Colors[ImGuiCol_NavCursor] = ImVec4(0.98f, 0.78f, 0.34f, 1.0f);
    st.FrameRounding = 12;
    st.WindowRounding = 16;
    st.ChildRounding = 12;
    st.PopupRounding = 12;
    st.GrabRounding = 10;
    st.ScrollbarRounding = 10;
    st.FrameBorderSize = 1.0f;
    st.WindowBorderSize = 1.0f;"""
if ls.count(style_old) != 1:
    raise SystemExit("launcher.mm: theme style anchor changed; refusing partial patch")
launcher.write_text(ls.replace(style_old, style_new, 1), encoding="utf-8")

print("Applied Hylian shield / Sheikah rune controls and Zelda FPS + battery-temperature HUD.")


# BOTW-Sout: Launcher 2 only, native game code only, and no Portuguese/Brazil labels.
# The native setup must never offer the recompiled path: selecting game files prepares them
# directly for Native mode and does not launch the on-device code builder.
launcher = ROOT / "launcher.mm"
ls = launcher.read_text(encoding="utf-8")
mode_old = """                    static const char *const modes[] = {"Recompiled", "Native (experimental)"};
                    int m = g_settings.native_code ? 1 : 0;
                    if (busy) opt_disable_next();
                    opt_choice("Game code", &m, modes, 2, 0,
                               "Recompiled: the setup rebuilds the game's code for this phone from your files (once, it may "
                               "take a while). Set up this way, the game can still run natively: Video > Native game code.\\n\\n"
                               "Native: the game's own code runs directly on the phone's CPU, so the setup only copies the "
                               "files - no build. An experiment. Switching to Recompiled later means building the game code "
                               "then.");
                    if ((m == 1) != g_settings.native_code) {
                        g_settings.native_code = m == 1;
                        settings_save();
                        status = check_game_files(g_root);
                    }"""
mode_new = """                    g_settings.native_code = true;
                    settings_save();
                    opt_info("Código del juego", "Nativo", "El juego usa su código original directamente en el teléfono. La preparación no compila código adicional.");"""
if ls.count(mode_old) != 1:
    if 'opt_info("Código del juego", "Nativo"' not in ls:
        raise SystemExit("launcher.mm native/recompiled selector changed; refusing unsafe patch")
else:
    ls = ls.replace(mode_old, mode_new, 1)

# Remove region notes that mentioned Portuguese/Brazil; keep neutral version descriptions.
notes_old = """        "The game's first release, without updates.",
        "An update of the game.",
        "An update of the game, in Brazilian Portuguese too. 60 fps and widescreen (Video settings) work in this one.",
        "The game's last update (2025), in Brazilian Portuguese too. Being brought up: expect problems."};"""
notes_new = """        "Versión inicial del juego.",
        "Actualización del juego.",
        "Actualización del juego.",
        "Última actualización del juego."};"""
if ls.count(notes_old) == 1:
    ls = ls.replace(notes_old, notes_new, 1)
elif "in Brazilian Portuguese" in ls:
    raise SystemExit("launcher.mm version notes changed; refusing partial language cleanup")

# Give the built-in landscape a new midnight Sheikah / cyan atmosphere with a Hylian-gold horizon.
if ls.count("const struct { float at; ImU32 c; } v[] = {{0, UI_RGBA(0x0B, 0x20, 0x27, 0xEF)}, {0.35f, UI_RGBA(0x0E, 0x22, 0x25, 0x42)},\n                                                   {0.75f, UI_RGBA(0x0A, 0x1B, 0x24, 0x40)}, {1, UI_RGBA(0x10, 0x21, 0x2B, 0xC2)}};") != 1 or ls.count("const struct { float at; ImU32 c; } hz[] = {{0, UI_RGBA(0x0A, 0x1A, 0x20, 0xF5)}, {0.31f, UI_RGBA(0x0C, 0x20, 0x26, 0xE8)},\n                                                    {0.64f, UI_RGBA(0x10, 0x26, 0x2A, 0x73)}, {1, UI_RGBA(0x11, 0x2C, 0x32, 0x2B)}};") != 1:
    raise SystemExit("Launcher 2 background gradient anchors changed")
ls = ls.replace("const struct { float at; ImU32 c; } v[] = {{0, UI_RGBA(0x0B, 0x20, 0x27, 0xEF)}, {0.35f, UI_RGBA(0x0E, 0x22, 0x25, 0x42)},\n                                                   {0.75f, UI_RGBA(0x0A, 0x1B, 0x24, 0x40)}, {1, UI_RGBA(0x10, 0x21, 0x2B, 0xC2)}};", "const struct { float at; ImU32 c; } v[] = {{0, UI_RGBA(0x04, 0x12, 0x2C, 0xF2)}, {0.35f, UI_RGBA(0x05, 0x28, 0x43, 0x68)},\n                                                   {0.75f, UI_RGBA(0x08, 0x3C, 0x50, 0x5A)}, {1, UI_RGBA(0x0B, 0x1A, 0x30, 0xD8)}};", 1)
ls = ls.replace("const struct { float at; ImU32 c; } hz[] = {{0, UI_RGBA(0x0A, 0x1A, 0x20, 0xF5)}, {0.31f, UI_RGBA(0x0C, 0x20, 0x26, 0xE8)},\n                                                    {0.64f, UI_RGBA(0x10, 0x26, 0x2A, 0x73)}, {1, UI_RGBA(0x11, 0x2C, 0x32, 0x2B)}};", "const struct { float at; ImU32 c; } hz[] = {{0, UI_RGBA(0x05, 0x14, 0x2A, 0xF8)}, {0.31f, UI_RGBA(0x08, 0x27, 0x43, 0xE8)},\n                                                    {0.64f, UI_RGBA(0x11, 0x46, 0x59, 0x88)}, {1, UI_RGBA(0xD1, 0xA5, 0x52, 0x42)}};", 1)
ls = ls.replace(
    "// (design/mobile-menu-v2: TELA-INICIAL.md, CARROSSEL-INICIAL.md, home.css) The Great Plateau under two gradients;",
    "// BOTW-Sout Launcher 2: midnight Sheikah sky, teal atmospheric layers and Hylian-gold horizon;"
)
launcher.write_text(ls, encoding="utf-8")

# Native mode is the only supported selection, including for existing settings files.
settings = Path("vendor/botw-recomp-android/runtime/settings.c")
st = settings.read_text(encoding="utf-8")
st = st.replace(".native_code = false,       // (an experiment: runtime/native.c)",
                ".native_code = true,        // BOTW-Sout: Native mode only")
language_line = "    g_settings.language = 13;  // BOTW-Sout: force Spanish (Latin America)"
if language_line in st:
    st = st.replace(language_line, "    g_settings.native_code = true;  // BOTW-Sout: Native only\\n" + language_line, 1)
else:
    load_end = "    fclose(f);\\n    if (!pad_gyro_axes_rev_key)"
    if load_end in st:
        st = st.replace(load_end, "    fclose(f);\\n#ifdef __ANDROID__\\n    g_settings.native_code = true;\\n    g_settings.language = 13;  // Spanish (Latin America)\\n#endif\\n    if (!pad_gyro_axes_rev_key", 1)
    elif "g_settings.native_code = true;" not in st:
        raise SystemExit("settings.c load completion anchor changed")
settings.write_text(st, encoding="utf-8")

# Remove the in-game toggle too; the game remains in Native mode after launch.
menu = ROOT / "menu.mm"
m = menu.read_text(encoding="utf-8")
native_toggle = """    opt_toggle("Native game code (experimental)", &g_settings.native_code, false,
               "Runs the game's own code directly on the phone's CPU instead of the game code built at setup: no build "
               "needed. An experiment - report what goes wrong. Applies the next time the game starts.");"""
if m.count(native_toggle) == 1:
    m = m.replace(native_toggle, '    g_settings.native_code = true;  // BOTW-Sout: Native is the only game-code mode.\n    opt_info("Código del juego", "Nativo", "Modo único de ejecución.");', 1)
elif 'opt_toggle("Native game code (experimental)"' in m:
    raise SystemExit("menu.mm native mode toggle changed; refusing partial patch")
menu.write_text(m, encoding="utf-8")

# Hide the Portuguese (Brazil) language entry from Spanish UI; internal game-region support remains untouched.
es = ROOT / "i18n_es.inc"
es_text = es.read_text(encoding="utf-8")
es_text = es_text.replace('{"Portuguese (Brazil)",\n "Portugués (Brasil)"},\n', "")
es.write_text(es_text, encoding="utf-8")

print("Launcher 2: Native-only setup, automatic native selection, Spanish labels and no Brazil/Portuguese wording.")


# Use the alternate wilderness landscape as Launcher 2's actual background artwork.
gradle = Path("vendor/botw-recomp-android/android/botwrecompandroid/app/build.gradle.kts")
gt = gradle.read_text(encoding="utf-8")
bg_old = 'val background = repo.resolve("assets/artwork/great-plateau-background-v2.png")'
bg_new = 'val background = repo.resolve("assets/artwork/wilderness-background-v1.png")'
if bg_old in gt:
    gt = gt.replace(bg_old, bg_new, 1)
elif bg_new not in gt:
    raise SystemExit("Android background asset declaration changed; refusing partial patch")
gradle.write_text(gt, encoding="utf-8")

# Match both runtime fallbacks to the same wilderness artwork.
theme = ROOT / "ui_theme.mm"
tt = theme.read_text(encoding="utf-8")
tt = tt.replace('"assets/artwork/great-plateau-background-v2.png"', '"assets/artwork/wilderness-background-v1.png"')
theme.write_text(tt, encoding="utf-8")
ls = launcher.read_text(encoding="utf-8")
ls = ls.replace('"assets/artwork/great-plateau-background-v2.png"', '"assets/artwork/wilderness-background-v1.png"')
# Use the requested Spanish installation status.
ls = ls.replace('tr(state == 0 ? "Installation ready" :', 'tr(state == 0 ? "Instalación completa" :')
launcher.write_text(ls, encoding="utf-8")
print("Launcher 2 now bundles the wilderness landscape and shows 'Instalación completa'.")


# Persist Native-only mode across app restarts and every selected game-version profile.
settings = Path("vendor/botw-recomp-android/runtime/settings.c")
st = settings.read_text(encoding="utf-8")
st = st.replace(".native_code = false,       // (an experiment: runtime/native.c)",
                ".native_code = true,        // BOTW-Sout: Native mode only")
loaded_anchor = '    LOG("[settings] loaded %s' + chr(92) + 'n", SETTINGS_FILE);'
if st.count(loaded_anchor) != 1:
    raise SystemExit("settings.c: could not find the end of settings_load to persist Native mode")
if "BOTW-Sout: Native mode forced after loading saved settings" not in st:
    st = st.replace(loaded_anchor, loaded_anchor + chr(10) +
        "    g_settings.native_code = true;  // BOTW-Sout: Native mode forced after loading saved settings", 1)
settings.write_text(st, encoding="utf-8")

# The upstream launcher already writes the selected version to VERSION_FILE and automatically
# switches to the version just imported after extraction succeeds. Keep that behavior explicit.
if "g_set_up_version = ok ? rt_game_dir_version(dest.c_str()) : 0;" not in ls:
    raise SystemExit("launcher.mm setup completion/version persistence hook changed")
if "if (set_up && set_up != rt_game_version())" not in ls or "switch_to_version(set_up);" not in ls:
    raise SystemExit("launcher.mm automatic version selection hook changed")
if "bool pressed = menu_item(\"PLAY\", status.empty());" not in ls:
    raise SystemExit("launcher.mm PLAY readiness check changed")
ls = ls.replace('tr(state == 0 ? "Instalación completa" :',
                'tr(state == 0 ? "Juego activo" :', 1)
launcher.write_text(ls, encoding="utf-8")

print("BOTW-Sout: Native mode is forced after loading saved settings; successful setup keeps the selected game version active on next launch.")
