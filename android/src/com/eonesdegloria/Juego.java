package com.eonesdegloria;

import android.app.Activity;
import android.os.Bundle;
import android.view.View;
import android.webkit.MimeTypeMap;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.IOException;

// Toda la aplicación: una pantalla con el juego web (la carpeta dist, guardada en assets) a pantalla completa.
public class Juego extends Activity {
  // Los módulos de JavaScript no cargan desde file://, así que los archivos se sirven bajo una dirección https que no sale del teléfono.
  static final String ORIGEN = "https://appassets.androidplatform.net/";
  WebView web;

  @Override protected void onCreate(Bundle guardado) {
    super.onCreate(guardado);
    web = new WebView(this);
    WebSettings ajustes = web.getSettings();
    ajustes.setJavaScriptEnabled(true);
    ajustes.setDomStorageEnabled(true); // la partida se guarda en localStorage
    web.setWebViewClient(new WebViewClient() {
      @Override public WebResourceResponse shouldInterceptRequest(WebView vista, WebResourceRequest peticion) {
        if (!peticion.getUrl().toString().startsWith(ORIGEN)) return null;
        String ruta = peticion.getUrl().getPath().substring(1);
        if (ruta.isEmpty()) ruta = "index.html";
        try {
          return new WebResourceResponse(tipo(ruta), null, getAssets().open(ruta));
        } catch (IOException e) {
          return new WebResourceResponse("text/plain", null, 404, "No existe", null, new ByteArrayInputStream(new byte[0]));
        }
      }
    });
    setContentView(web);
    web.loadUrl(ORIGEN);
  }

  static String tipo(String ruta) {
    String extension = ruta.substring(ruta.lastIndexOf('.') + 1).toLowerCase();
    // Un módulo solo se ejecuta si llega con tipo de JavaScript, y WebAssembly con el suyo.
    if (extension.equals("js")) return "text/javascript";
    if (extension.equals("wasm")) return "application/wasm";
    String tipo = MimeTypeMap.getSingleton().getMimeTypeFromExtension(extension);
    return tipo != null ? tipo : "application/octet-stream";
  }

  // Al salir de la aplicación se paran el juego y la música.
  @Override protected void onPause() { super.onPause(); web.onPause(); }
  @Override protected void onResume() { super.onResume(); web.onResume(); }

  @Override public void onWindowFocusChanged(boolean conFoco) {
    super.onWindowFocusChanged(conFoco);
    if (conFoco) web.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
        | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
  }
}
