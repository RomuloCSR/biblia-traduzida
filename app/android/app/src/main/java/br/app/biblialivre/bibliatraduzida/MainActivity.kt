package br.app.biblialivre.bibliatraduzida

import android.annotation.SuppressLint
import android.app.Activity
import android.content.ActivityNotFoundException
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient

/**
 * Bíblia Traduzida 1.0: uma tela só, com WebView que abre a tela única do leitor
 * (assets/ui/index.html, copiada de app/ui no build). Sem internet.
 * - JavaScript e DOM storage ligados (localStorage guarda o último capítulo, a letra, a cor e o modo).
 * - Ponte BibliaApp: copiar(texto) e compartilhar(titulo, texto) para o Copiar e o Enviar.
 * - Voltar do Android: fecha o painel aberto (BibliaVoltar) e só sai do app na leitura.
 * - Links http/https (GitHub e site, no Sobre) abrem no navegador do celular.
 */
class MainActivity : Activity() {

    private lateinit var web: WebView

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        web = WebView(this)
        setContentView(web)

        with(web.settings) {
            javaScriptEnabled = true
            domStorageEnabled = true
            allowContentAccess = false
            setSupportZoom(false)
        }
        web.setBackgroundColor(0xFFFAF8F5.toInt())
        web.addJavascriptInterface(Ponte(), "BibliaApp")

        web.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                val url = request.url
                if (url.scheme == "file") return false
                abrirFora(url)
                return true
            }
        }

        if (savedInstanceState != null) {
            web.restoreState(savedInstanceState)
        } else {
            web.loadUrl("file:///android_asset/ui/index.html")
        }
    }

    inner class Ponte {
        @JavascriptInterface
        fun copiar(texto: String) {
            runOnUiThread {
                val cm = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                cm.setPrimaryClip(ClipData.newPlainText("Bíblia Traduzida", texto))
            }
        }

        @JavascriptInterface
        fun compartilhar(titulo: String, texto: String) {
            runOnUiThread {
                val envio = Intent(Intent.ACTION_SEND).apply {
                    type = "text/plain"
                    putExtra(Intent.EXTRA_SUBJECT, titulo)
                    putExtra(Intent.EXTRA_TEXT, texto)
                }
                try {
                    startActivity(Intent.createChooser(envio, "Enviar"))
                } catch (e: ActivityNotFoundException) {
                    // Nenhum app para compartilhar: não faz nada.
                }
            }
        }
    }

    private fun abrirFora(url: Uri) {
        if (url.scheme != "http" && url.scheme != "https") return
        try {
            startActivity(Intent(Intent.ACTION_VIEW, url))
        } catch (e: ActivityNotFoundException) {
            // Sem navegador no aparelho: não faz nada.
        }
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        web.saveState(outState)
    }

    @Deprecated("Activity simples: o Voltar é tratado aqui para fechar o painel aberto.")
    override fun onBackPressed() {
        web.evaluateJavascript("(window.BibliaVoltar ? window.BibliaVoltar() : 'sair')") { resposta ->
            if (resposta == null || resposta == "\"sair\"" || resposta == "null") finish()
        }
    }

    override fun onDestroy() {
        web.destroy()
        super.onDestroy()
    }
}
