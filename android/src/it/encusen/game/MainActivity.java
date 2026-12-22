package it.encusen.game;
import android.app.Activity;import android.content.Intent;import android.content.SharedPreferences;import android.net.Uri;import android.os.Build;import android.os.Bundle;import android.view.View;import android.view.WindowManager;import android.webkit.JavascriptInterface;import android.webkit.ValueCallback;import android.webkit.WebChromeClient;import android.webkit.WebResourceError;import android.webkit.WebResourceRequest;import android.webkit.WebResourceResponse;import android.webkit.WebSettings;import android.webkit.WebView;import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;import java.io.File;import java.io.FileInputStream;import java.io.FileOutputStream;import java.io.InputStream;import java.util.HashMap;
/* Guscio: il gioco si carica dal sito (si aggiorna da solo e il service worker lo tiene per giocare offline).
   Se il sito non risponde e non c'e' ancora una copia, usa i file dentro l'APK, sempre allo stesso indirizzo
   (cosi' salvataggi e profilo restano gli stessi). Al primo avvio copia i dati della vecchia app (file://). */
public class MainActivity extends Activity{
 private WebView w;private SharedPreferences sp;private String SITE,PATH;private volatile boolean off=false;private String auth;private boolean pronto;
 @Override protected void onCreate(Bundle b){super.onCreate(b);
  String ch=getPackageName().endsWith(".alpha")?"alpha/":getPackageName().endsWith(".beta")?"beta/":"";
  SITE="https://k4rl33.github.io/age-of-encusen/"+ch;PATH=Uri.parse(SITE).getPath();
  sp=getSharedPreferences("guscio",MODE_PRIVATE);
  getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON|WindowManager.LayoutParams.FLAG_FULLSCREEN);
  w=new WebView(this);WebSettings s=w.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setMediaPlaybackRequiresUserGesture(false);s.setSupportZoom(false);s.setBuiltInZoomControls(false);s.setAllowFileAccess(false);s.setAllowContentAccess(false);
  w.addJavascriptInterface(new Bridge(),"EncusenApp");w.setWebChromeClient(new WebChromeClient());w.setWebViewClient(new C());w.setBackgroundColor(0xFF0B0907);
  setContentView(w);hide();
  if(Build.VERSION.SDK_INT>=33)getOnBackInvokedDispatcher().registerOnBackInvokedCallback(android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT,new android.window.OnBackInvokedCallback(){public void onBackInvoked(){moveTaskToBack(true);}});
  prendi(getIntent());
  if(b!=null&&sp.getBoolean("rec2",false))w.restoreState(b);else go();}
 /* accesso al profilo: il browser riapre l'app con encusen://auth?code=... e il gioco (ONL.cb in online.js) completa l'accesso.
    Se la pagina non e' ancora pronta l'indirizzo aspetta; quello di un avvio dalla cronologia e' vecchio e si ignora. */
 @Override protected void onNewIntent(Intent i){super.onNewIntent(i);setIntent(i);prendi(i);consegna();}
 private void prendi(Intent i){Uri u=i==null?null:i.getData();if(u==null||!"encusen".equals(u.getScheme())||!"auth".equals(u.getHost()))return;
  if((i.getFlags()&Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY)==0)auth=u.toString();i.setData(null);}
 private void consegna(){if(auth==null||!pronto)return;String q=org.json.JSONObject.quote(auth);auth=null;
  w.evaluateJavascript("(function f(n){if(window.ONL&&ONL.cb)ONL.cb("+q+");else if(n)setTimeout(function(){f(n-1)},250)})(60)",null);}
 private File migF(){return new File(getFilesDir(),"vecchia-app.json");}
 /* 1) legge i dati della vecchia app  2) li importa sul sito  3) apre il gioco */
 /* rec2 (1.9.1): rilegge sempre una volta i dati della vecchia app e li UNISCE al profilo del sito (recupero per chi li aveva persi) */
 private boolean letto=false;private String avviso=null;
 private void go(){if(sp.getBoolean("rec2",false))w.loadUrl(SITE);else if(!letto)w.loadUrl("file:///android_asset/guscio-mig.html");else w.loadUrl(SITE+"guscio-imp.html");}
 private String asset(String n){try{InputStream in=getAssets().open(n);java.io.ByteArrayOutputStream o=new java.io.ByteArrayOutputStream();byte[] b=new byte[8192];int k;while((k=in.read(b))>0)o.write(b,0,k);in.close();return o.toString("UTF-8");}catch(Exception e){return null;}}
 private void hide(){if(Build.VERSION.SDK_INT>=19)getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY|View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_LAYOUT_STABLE|View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);}
 @Override public void onWindowFocusChanged(boolean f){super.onWindowFocusChanged(f);if(f)hide();}
 @Override protected void onSaveInstanceState(Bundle o){super.onSaveInstanceState(o);w.saveState(o);}
 @Override protected void onPause(){super.onPause();w.onPause();}
 @Override protected void onResume(){super.onResume();w.onResume();}
 @Override public void onBackPressed(){moveTaskToBack(true);}
 private static String mime(String p){p=p.toLowerCase();if(p.endsWith(".html"))return "text/html";if(p.endsWith(".js"))return "application/javascript";if(p.endsWith(".json"))return "application/json";if(p.endsWith(".webp"))return "image/webp";if(p.endsWith(".png"))return "image/png";if(p.endsWith(".jpg")||p.endsWith(".jpeg"))return "image/jpeg";if(p.endsWith(".mp4"))return "video/mp4";if(p.endsWith(".mp3"))return "audio/mpeg";if(p.endsWith(".ogg"))return "audio/ogg";if(p.endsWith(".css"))return "text/css";if(p.endsWith(".svg"))return "image/svg+xml";return "application/octet-stream";}
 private static WebResourceResponse resp(String m,int code,InputStream in){HashMap<String,String> h=new HashMap<String,String>();h.put("Cache-Control","no-store");h.put("Access-Control-Allow-Origin","*");return new WebResourceResponse(m,m.startsWith("text")||m.contains("javascript")||m.contains("json")?"utf-8":null,code,code==200?"OK":"Not Found",h,in);}
 private void offline(){if(off)return;off=true;runOnUiThread(new Runnable(){public void run(){w.stopLoading();w.loadUrl(SITE);}});}
 class C extends WebViewClient{
  @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){
   Uri u=r.getUrl();String p=u.getPath();if(!"https".equals(u.getScheme())||!"k4rl33.github.io".equals(u.getHost())||p==null||!p.startsWith(PATH))return null;
   p=p.substring(PATH.length());
   if(p.equals("guscio-imp.html"))return resp("text/html",200,new ByteArrayInputStream("<!doctype html><meta charset=utf-8><body style=background:#0b0907></body>".getBytes()));
   if(!off)return null;
   if(p.length()==0||p.endsWith("/"))p+="index.html";
   if(p.equals("sw.js")||p.endsWith("version.json"))return resp("text/plain",404,new ByteArrayInputStream(new byte[0]));
   try{return resp(mime(p),200,getAssets().open(p));}catch(Exception e){return resp("text/plain",404,new ByteArrayInputStream(new byte[0]));}}
  @Override public void onReceivedError(WebView v,WebResourceRequest r,WebResourceError e){if(r.isForMainFrame()&&r.getUrl().toString().startsWith(SITE))offline();}
  @Override public void onReceivedHttpError(WebView v,WebResourceRequest r,WebResourceResponse e){if(r.isForMainFrame()&&r.getUrl().toString().startsWith(SITE)&&e.getStatusCode()>=400)offline();}
  @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){String u=r.getUrl().toString();if(u.startsWith(SITE)||u.startsWith("file:///android_asset/"))return false;
   try{startActivity(new Intent(Intent.ACTION_VIEW,r.getUrl()));}catch(Exception e){}return true;}
  @Override public void onPageStarted(WebView v,String url,android.graphics.Bitmap b){pronto=false;}
  @Override public void onPageFinished(final WebView v,String url){
   if(url.startsWith(SITE)&&!url.equals(SITE+"guscio-imp.html")){pronto=true;consegna();if(avviso!=null){String q=org.json.JSONObject.quote(avviso);avviso=null;
    v.evaluateJavascript("(function(t){var d=document.createElement('div');d.textContent=t;d.style.cssText='position:fixed;left:6%;right:6%;top:14%;z-index:2147483647;background:#2a1d12;color:#f3e2b8;border:2px solid #b8893c;border-radius:10px;padding:14px 16px;font:600 16px/1.35 sans-serif;text-align:center;box-shadow:0 6px 24px #000a';document.body.appendChild(d);d.onclick=function(){d.remove()};setTimeout(function(){d.remove()},9000)})("+q+")",null);}}
   if(!url.equals(SITE+"guscio-imp.html"))return;
   String j="{}";File f=migF();try{if(f.exists()){FileInputStream in=new FileInputStream(f);byte[] d=new byte[(int)f.length()];int o=0,n;while(o<d.length&&(n=in.read(d,o,d.length-o))>0)o+=n;in.close();j=new String(d,"UTF-8");}}catch(Exception e){}
   String u=asset("guscio-unisci.js");if(u==null)u="(function(d){var n=0;try{for(var k in d){if(localStorage.getItem(k)===null){localStorage.setItem(k,d[k]);n++}}}catch(e){}return JSON.stringify({n:n,w:0,c:0,h:0})})";
   v.evaluateJavascript(u+"("+j+")",new ValueCallback<String>(){public void onReceiveValue(String r){
    try{org.json.JSONObject o=new org.json.JSONObject(new org.json.JSONArray("["+r+"]").getString(0));int vw=o.optInt("w"),vc=o.optInt("c"),vh=o.optInt("h");
     if(vw+vc+vh>0)avviso="Vecchio salvataggio recuperato: "+vw+(vw==1?" vittoria":" vittorie")+(vc>0?", "+vc+(vc==1?" carta":" carte"):"")+(vh>0?", "+vh+(vh==1?" eroe":" eroi"):"")+".";
     else if(o.optInt("k")>0)avviso="Vecchio salvataggio controllato"+(o.optInt("o")>=0?" ("+o.optInt("o")+(o.optInt("o")==1?" vittoria":" vittorie")+")":"")+": niente da recuperare.";}catch(Exception e){}
    sp.edit().putBoolean("mig",true).putBoolean("imp",true).putBoolean("rec2",true).apply();v.loadUrl(SITE);}});}
 }
 public class Bridge{
  @JavascriptInterface public void mig(String j){try{FileOutputStream o=new FileOutputStream(migF());o.write((j==null||j.length()==0?"{}":j).getBytes("UTF-8"));o.close();}catch(Exception e){}letto=true;runOnUiThread(new Runnable(){public void run(){go();}});}
  /* l'avviso "nuova versione" del sito voleva scaricare l'APK: ora basta ricaricare la pagina dal sito */
  @JavascriptInterface public void openUrl(final String u){runOnUiThread(new Runnable(){public void run(){if(u!=null&&u.toLowerCase().endsWith(".apk")){w.clearCache(false);w.loadUrl(SITE);return;}try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(u)));}catch(Exception e){}}});}
  @JavascriptInterface public void share(final String t){runOnUiThread(new Runnable(){public void run(){try{Intent i=new Intent(Intent.ACTION_SEND);i.setType("text/plain");i.putExtra(Intent.EXTRA_TEXT,t);startActivity(Intent.createChooser(i,"Condividi"));}catch(Exception e){}}});}
  @JavascriptInterface public String version(){try{return getPackageManager().getPackageInfo(getPackageName(),0).versionName;}catch(Exception e){return "";}}
  @JavascriptInterface public String guscio(){return "2";} /* 2 = sa tornare dal browser dopo l'accesso */
 }
}
