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
# The SDL launcher is the game-file/settings screen: show it in portrait.
native.set(A+"screenOrientation", "portrait")
orient = next((x for x in app.findall("meta-data") if x.get(A+"name") == "SDL_ENV.SDL_ORIENTATIONS"), None)
if orient is None:
    orient = ET.SubElement(app, "meta-data", {A+"name":"SDL_ENV.SDL_ORIENTATIONS"})
orient.set(A+"value", "Portrait LandscapeLeft LandscapeRight")
for old in list(app.findall("activity")):
    if old.get(A+"name") == ".BOTWSoutLauncherActivity":
        app.remove(old)
launch = ET.Element("activity", {A+"name":".BOTWSoutLauncherActivity", A+"screenOrientation":"portrait", A+"exported":"true"})
flt = ET.SubElement(launch, "intent-filter")
ET.SubElement(flt, "action", {A+"name":"android.intent.action.MAIN"})
ET.SubElement(flt, "category", {A+"name":"android.intent.category.LAUNCHER"})
app.insert(0, launch)
tree.write(manifest, encoding="utf-8", xml_declaration=True)

# Route native stderr/logcat output into an app-private external-files log so it can be exported without adb.
native_java = base / "java/com/botwrecompandroid/BOTWRecompAndroidActivity.java"
native_text = native_java.read_text(encoding="utf-8")
native_anchor = '            setenv("LARECOMP_LAST_EXIT", lastExit());\n            setenv("LARECOMP_BOOT_STATE", bootState());'
native_replacement = native_anchor + """
            // BOTW-Sout: Spanish menus, no upstream update banners, and direct native boot.
            setenv("LARECOMP_HOST_LANG", "es");
            setenv("LARECOMP_NO_UPDATE_CHECK", "1");
            setenv("LARECOMP_NO_BANNER", "1");
            // Keep the engine start screen enabled: it owns game-folder setup, build progress and Settings.
            File diagnosticLog = new File(getExternalFilesDir(null), "botw-sout-runtime.log");
            setenv("LARECOMP_LOG_FILE", diagnosticLog.getAbsolutePath());"""
if native_anchor not in native_text:
    raise SystemExit("Upstream startup diagnostic insertion point changed; refusing unsafe patch")
native_text = native_text.replace(native_anchor, native_replacement, 1)
game_running_anchor = """        if (a == null) return;
        if (on) GameKeepAlive.ensure(a);
        else GameKeepAlive.stop(a);"""
game_running_replacement = """        if (a == null) return;
        // BOTW-Sout: setup/settings is portrait; gameplay is sensor landscape.
        a.runOnUiThread(() -> a.setRequestedOrientation(on
                ? android.content.pm.ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
                : android.content.pm.ActivityInfo.SCREEN_ORIENTATION_PORTRAIT));
        if (on) GameKeepAlive.ensure(a);
        else GameKeepAlive.stop(a);"""
if native_text.count(game_running_anchor) != 1:
    raise SystemExit("Upstream gameRunning orientation hook changed; refusing unsafe patch")
native_text = native_text.replace(game_running_anchor, game_running_replacement, 1)
native_java.write_text(native_text, encoding="utf-8")

# Guard an upstream ImGui focus call: a selected version row can yield item ID 0,
# which triggers IM_ASSERT(id != 0) in ImGui::SetFocusID and aborts launcher_run.
launcher_cpp = Path("vendor/botw-recomp-android/runtime/ui/launcher.mm")
launcher_text = launcher_cpp.read_text(encoding="utf-8")
focus_old = '        if (focus && v == cur) ImGui::SetFocusID(ImGui::GetItemID(), ImGui::GetCurrentWindow());'
focus_new = '        if (focus && v == cur) { ImGuiID id = ImGui::GetItemID(); if (id != 0) ImGui::SetFocusID(id, ImGui::GetCurrentWindow()); }'
if focus_old not in launcher_text:
    raise SystemExit("Expected ImGui focus call changed upstream; refusing unsafe patch")
launcher_text = launcher_text.replace(focus_old, focus_new, 1)
launcher_cpp.write_text(launcher_text, encoding="utf-8")

java.parent.mkdir(parents=True, exist_ok=True)
java.write_text(r'''package com.botwrecompandroid;
import android.app.Activity;
import android.content.Intent;
import android.graphics.Typeface;
import android.graphics.BitmapFactory;
import android.graphics.drawable.BitmapDrawable;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.*;
import java.io.*;
public final class BOTWSoutLauncherActivity extends Activity {
  static final int BG=0xff061522, PANEL=0xe8092639, GOLD=0xffe8bd68, CREAM=0xfffff4d8, CYAN=0xff55dfff;
  static final int REQ_EXPORT=7102, REQ_BACKGROUND=7103;
  ScrollView rootScroll;
  GradientDrawable bg(int c,int r,boolean border){ GradientDrawable d=new GradientDrawable(); d.setColor(c); d.setCornerRadius(r); if(border)d.setStroke(2,GOLD); return d; }
  TextView label(String s,int z,int c,boolean b){ TextView t=new TextView(this); t.setText(s); t.setTextSize(z); t.setTextColor(c); t.setGravity(Gravity.CENTER); if(b)t.setTypeface(Typeface.create("serif",Typeface.BOLD)); return t; }
  void space(LinearLayout p,int h){ p.addView(new android.view.View(this),new LinearLayout.LayoutParams(1,h)); }
  static final class AncientFrame extends android.view.View {
    final android.graphics.Paint p = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
    AncientFrame(Activity a){ super(a); setClickable(false); setFocusable(false); setLayerType(android.view.View.LAYER_TYPE_SOFTWARE,null); }
    @Override protected void onDraw(android.graphics.Canvas c){
      super.onDraw(c);
      float d=getResources().getDisplayMetrics().density, w=getWidth(), h=getHeight(), m=8*d;
      p.setStyle(android.graphics.Paint.Style.STROKE); p.setStrokeWidth(2*d); p.setColor(CYAN); p.setAlpha(220);
      c.drawRoundRect(m,m,w-m,h-m,20*d,20*d,p);
      p.setStrokeWidth(1.2f*d); p.setColor(GOLD); p.setAlpha(235);
      c.drawRoundRect(m+5*d,m+5*d,w-m-5*d,h-m-5*d,16*d,16*d,p);
      p.setStyle(android.graphics.Paint.Style.FILL);
      float[][] pts={{m+18*d,m+18*d},{w-m-18*d,m+18*d},{m+18*d,h-m-18*d},{w-m-18*d,h-m-18*d}};
      for(float[] q:pts){
        p.setColor(GOLD); p.setAlpha(225); c.drawCircle(q[0],q[1],5*d,p);
        p.setColor(CYAN); p.setAlpha(230);
        android.graphics.Path path=new android.graphics.Path();
        path.moveTo(q[0],q[1]-9*d); path.lineTo(q[0]+7*d,q[1]); path.lineTo(q[0],q[1]+9*d); path.lineTo(q[0]-7*d,q[1]); path.close(); c.drawPath(path,p);
        p.setStyle(android.graphics.Paint.Style.STROKE); p.setStrokeWidth(1.2f*d); p.setColor(GOLD); c.drawCircle(q[0],q[1],13*d,p); p.setStyle(android.graphics.Paint.Style.FILL);
      }
    }
  }
  File runtimeLog(){ return new File(getExternalFilesDir(null), "botw-sout-runtime.log"); }
  void chooseBackground(){ Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT); i.addCategory(Intent.CATEGORY_OPENABLE); i.setType("image/*"); startActivityForResult(i,REQ_BACKGROUND); }
  void applyBackground(android.net.Uri uri){
    try { getContentResolver().takePersistableUriPermission(uri,Intent.FLAG_GRANT_READ_URI_PERMISSION); } catch(Exception ignored) {}
    getPreferences(0).edit().putString("launcher_background",uri.toString()).apply();
    try(InputStream in=getContentResolver().openInputStream(uri)){
      android.graphics.Bitmap bmp=BitmapFactory.decodeStream(in);
      if(bmp!=null && rootScroll!=null){ BitmapDrawable d=new BitmapDrawable(getResources(),bmp); d.setGravity(Gravity.FILL); rootScroll.setBackground(d); }
    }catch(Exception ignored){}
  }
  void exportLog(){
    File log=runtimeLog();
    if(!log.exists() || log.length()==0){ new android.app.AlertDialog.Builder(this).setTitle("Diagnóstico").setMessage("Todavía no hay registro del motor. Pulsa ABRIR BOTW, reproduce el error y vuelve a exportar.").setPositiveButton("OK",null).show(); return; }
    Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT); i.addCategory(Intent.CATEGORY_OPENABLE); i.setType("text/plain"); i.putExtra(Intent.EXTRA_TITLE,"BOTW-Sout-diagnostico.txt");
    try { startActivityForResult(i,REQ_EXPORT); } catch(Exception e){ new android.app.AlertDialog.Builder(this).setTitle("No se pudo exportar").setMessage(e.toString()).setPositiveButton("OK",null).show(); }
  }
  @Override protected void onActivityResult(int requestCode,int resultCode,Intent data){
    super.onActivityResult(requestCode,resultCode,data);
    if(requestCode==REQ_BACKGROUND && resultCode==RESULT_OK && data!=null && data.getData()!=null){
      applyBackground(data.getData());
      new android.app.AlertDialog.Builder(this).setMessage("Imagen guardada como fondo del launcher.").setPositiveButton("OK",null).show();
    }
    if(requestCode==REQ_EXPORT && resultCode==RESULT_OK && data!=null && data.getData()!=null){
      try(InputStream in=new FileInputStream(runtimeLog()); OutputStream out=getContentResolver().openOutputStream(data.getData(),"wt")){
        if(out==null) throw new IOException("No se pudo abrir el destino");
        byte[] b=new byte[8192]; int n; while((n=in.read(b))!=-1) out.write(b,0,n);
        new android.app.AlertDialog.Builder(this).setTitle("Diagnóstico exportado").setMessage("Envía BOTW-Sout-diagnostico.txt para revisar el error.").setPositiveButton("OK",null).show();
      }catch(Exception e){ new android.app.AlertDialog.Builder(this).setTitle("Error al exportar").setMessage(e.toString()).setPositiveButton("OK",null).show(); }
    }
  }
  @Override public void onCreate(Bundle b){
    super.onCreate(b); setRequestedOrientation(1);
    getWindow().setStatusBarColor(BG); getWindow().setNavigationBarColor(BG);
    ScrollView scroll=new ScrollView(this); rootScroll=scroll; scroll.setFillViewport(true); scroll.setBackgroundColor(BG);
    int bgId=getResources().getIdentifier("botw_sout_background","drawable",getPackageName());
    if(bgId!=0){ BitmapDrawable d=(BitmapDrawable)getResources().getDrawable(bgId,null); d.setGravity(Gravity.FILL); scroll.setBackground(d); }
    String savedBg=getPreferences(0).getString("launcher_background",null);
    if(savedBg!=null) try { applyBackground(android.net.Uri.parse(savedBg)); } catch(Exception ignored) {}
    LinearLayout page=new LinearLayout(this); page.setOrientation(1); page.setGravity(Gravity.CENTER_HORIZONTAL); page.setPadding(24,30,24,24); scroll.addView(page);
    space(page,48);
    page.addView(label("BOTW-Sout",34,GOLD,true)); page.addView(label("AVENTURA · EXPLORACIÓN · HYRULE",11,CYAN,true)); space(page,28);
    LinearLayout card=new LinearLayout(this); card.setOrientation(1); card.setPadding(20,24,20,22); card.setBackground(bg(PANEL,24,true)); page.addView(card,new LinearLayout.LayoutParams(-1,-2));
    card.addView(label("Preparado para la aventura",22,GOLD,true)); space(card,12);
    card.addView(label("Launcher vertical. El motor nativo cambia a horizontal al iniciar el juego.",14,CREAM,false)); space(card,22);
    Button start=new Button(this); start.setText("JUGAR"); start.setTextSize(18); start.setTextColor(BG); start.setTypeface(Typeface.create("serif",Typeface.BOLD)); start.setBackground(bg(CYAN,18,true)); card.addView(start,new LinearLayout.LayoutParams(-1,58));
    start.setOnClickListener(v->{ try { startActivity(new Intent(this,BOTWRecompAndroidActivity.class)); } catch(Throwable e){ new android.app.AlertDialog.Builder(this).setTitle("No se pudo abrir el motor").setMessage(e.getClass().getSimpleName()+": "+String.valueOf(e.getMessage())).setPositiveButton("Aceptar",null).show(); }});
    space(page,14);
    Button diag=new Button(this); diag.setText("DIAGNÓSTICO"); diag.setTextColor(CREAM); diag.setBackground(bg(PANEL,16,true)); page.addView(diag,new LinearLayout.LayoutParams(-1,54)); diag.setOnClickListener(v->exportLog());
    space(page,12);
    Button bgPick=new Button(this); bgPick.setText("IMAGEN DE FONDO"); bgPick.setTextColor(CREAM); bgPick.setBackground(bg(PANEL,16,true)); page.addView(bgPick,new LinearLayout.LayoutParams(-1,50)); bgPick.setOnClickListener(v->chooseBackground());
    space(page,18); page.addView(label("BOTW-Sout · Versión 1.1",12,GOLD,true));
    android.widget.FrameLayout framed = new android.widget.FrameLayout(this); framed.addView(scroll, new android.widget.FrameLayout.LayoutParams(-1,-1)); framed.addView(new AncientFrame(this), new android.widget.FrameLayout.LayoutParams(-1,-1)); setContentView(framed);
  }
}
''', encoding="utf-8")
# The branding step installs the user's JPG at this exact drawable ID.
# Do not copy the upstream PNG here: it collides with the branded JPG during
# :app:mergeStandardDebugResources (Android resource IDs ignore extensions).
drawable = base / "res/drawable-nodpi/botw_sout_background.png"
if drawable.exists():
    drawable.unlink()
print("Launcher background uses the branded JPG resource; removed conflicting upstream PNG.")
