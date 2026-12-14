#!/usr/bin/env python3
from pathlib import Path
import xml.etree.ElementTree as ET

base = Path("vendor/botw-recomp-android/android/botwrecompandroid/app/src/main")
manifest = base / "AndroidManifest.xml"
java = base / "java/com/botwrecompandroid/BOTWSoutLauncherActivity.java"
ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
A = "{http://schemas.android.com/apk/res/android}"
tree = ET.parse(manifest)
root = tree.getroot()
app = root.find("application")
native = next((x for x in app.findall("activity") if x.get(A+"name") == ".BOTWRecompAndroidActivity"), None)
if native is None:
    raise SystemExit("Upstream runtime activity missing")
for f in list(native.findall("intent-filter")):
    acts = [x.get(A+"name") for x in f.findall("action")]
    cats = [x.get(A+"name") for x in f.findall("category")]
    if "android.intent.action.MAIN" in acts and "android.intent.category.LAUNCHER" in cats:
        native.remove(f)
native.set(A+"exported", "false")
for old in list(app.findall("activity")):
    if old.get(A+"name") == ".BOTWSoutLauncherActivity":
        app.remove(old)
launch = ET.Element("activity", {A+"name":".BOTWSoutLauncherActivity", A+"screenOrientation":"portrait", A+"exported":"true"})
flt = ET.SubElement(launch, "intent-filter")
ET.SubElement(flt, "action", {A+"name":"android.intent.action.MAIN"})
ET.SubElement(flt, "category", {A+"name":"android.intent.category.LAUNCHER"})
app.insert(0, launch)
tree.write(manifest, encoding="utf-8", xml_declaration=True)

java.parent.mkdir(parents=True, exist_ok=True)
java.write_text(r'''package com.botwrecompandroid;
import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.*;
public final class BOTWSoutLauncherActivity extends Activity {
  static final int BG=0xff081c14, PANEL=0xff113424, GOLD=0xfff2c243, CREAM=0xfff4efd7;
  GradientDrawable bg(int c,int r,boolean border){ GradientDrawable d=new GradientDrawable(); d.setColor(c); d.setCornerRadius(r); if(border)d.setStroke(2,GOLD); return d; }
  TextView label(String s,int z,int c,boolean b){ TextView t=new TextView(this); t.setText(s); t.setTextSize(z); t.setTextColor(c); t.setGravity(Gravity.CENTER); if(b)t.setTypeface(Typeface.DEFAULT,Typeface.BOLD); return t; }
  void space(LinearLayout p,int h){ p.addView(new android.view.View(this),new LinearLayout.LayoutParams(1,h)); }
  @Override public void onCreate(Bundle b){
    super.onCreate(b); setRequestedOrientation(1);
    getWindow().setStatusBarColor(BG); getWindow().setNavigationBarColor(BG);
    ScrollView scroll=new ScrollView(this); scroll.setFillViewport(true); scroll.setBackgroundColor(BG);
    LinearLayout page=new LinearLayout(this); page.setOrientation(1); page.setGravity(Gravity.CENTER_HORIZONTAL); page.setPadding(24,30,24,24); scroll.addView(page);
    page.addView(label("△\n▽  ▽",48,GOLD,true),new LinearLayout.LayoutParams(-1,145));
    page.addView(label("BOTW-Sout",30,GOLD,true)); page.addView(label("THE LEGEND OF ZELDA",12,CREAM,true)); page.addView(label("BREATH OF THE WILD",16,CREAM,true)); space(page,28);
    LinearLayout card=new LinearLayout(this); card.setOrientation(1); card.setPadding(20,24,20,22); card.setBackground(bg(PANEL,24,true)); page.addView(card,new LinearLayout.LayoutParams(-1,-2));
    card.addView(label("Aventura en Hyrule",22,GOLD,true)); space(card,12);
    card.addView(label("Tu launcher permanece vertical. Al abrir el motor, la experiencia nativa del juego cambia a horizontal.",14,CREAM,false)); space(card,22);
    Button start=new Button(this); start.setText("ABRIR BOTW"); start.setTextSize(16); start.setTextColor(BG); start.setTypeface(Typeface.DEFAULT,Typeface.BOLD); start.setBackground(bg(GOLD,18,false)); card.addView(start,new LinearLayout.LayoutParams(-1,58));
    start.setOnClickListener(v->{ try { startActivity(new Intent(this,BOTWRecompAndroidActivity.class)); } catch(RuntimeException e){ new android.app.AlertDialog.Builder(this).setTitle("No se pudo abrir el motor").setMessage(e.getClass().getSimpleName()+": "+String.valueOf(e.getMessage())).setPositiveButton("Aceptar",null).show(); }});
    space(page,18); page.addView(label("Motor BOTWRecompAndroid · Vulkan",12,CREAM,false)); page.addView(label("Usa archivos extraídos de tu propia copia.",11,CREAM,false)); page.addView(label("BOTW-Sout · 0.1.0-alpha",10,GOLD,false));
    setContentView(scroll);
  }
}
''', encoding="utf-8")
print("Added portrait-only launcher activity; original BOTW engine remains landscape.")
