/* Bíblia Traduzida - apps 1.0: leitor (livros, capítulos, versículos, Anterior/Próximo, A−/A+,
   Copiar e Enviar, cores, modo claro/escuro, Sobre). Sem internet. O texto vem de dados/biblia.js.
   Guarda no aparelho (localStorage): último capítulo lido, tamanho da letra, cor e modo.

   Só para testes e capturas (não guarda nada quando usados):
     ?cap=43-3      abre João 3 (livro 1 a 66 - capítulo)
     ?marcar=16,17  marca esses versículos     ?sobre=1  abre o Sobre
     ?livros=1 / ?caps=1  abre o painel de livros / capítulos     ?tema=escuro&cor=azul (tema.js)
   Ponte dos apps (opcional): window.BibliaApp.copiar(texto) e .compartilhar(titulo, texto) no Android.
   O Android chama window.BibliaVoltar() no botão Voltar. */
(function () {
  "use strict";
  var LIVROS = window.BIBLIA.livros;
  var N_AT = 39;
  var SITE = "https://www.biblialivre.app.br/biblia-traduzida/";
  var CORES = ["padrao", "azul", "vinho", "verde"];
  var NOMES_COR = { padrao: "Padrão", azul: "Azul", vinho: "Vinho", verde: "Verde" };
  var busca = location.search;
  var TESTE = /[?&](cap|tema|cor|sobre|marcar|livros|caps|copiar)=/.test(busca);
  var raiz = document.documentElement;
  var $ = function (id) { return document.getElementById(id); };

  function ler(k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } }
  function guardar(k, v) { if (TESTE) return; try { window.localStorage.setItem(k, v); } catch (e) {} }
  function param(nome) {
    var m = new RegExp("[?&]" + nome + "=([^&#]*)").exec(busca);
    return m ? decodeURIComponent(m[1]) : null;
  }

  /* ---------- Estado: livro (0-65) e capítulo (1-n) ---------- */
  var E = { b: 0, c: 1 };
  (function () {
    var p = param("cap") || ler("traduzida-app-pos");
    var m = /^(\d+)-(\d+)$/.exec(p || "");
    if (m) {
      var b = parseInt(m[1], 10) - 1, c = parseInt(m[2], 10);
      if (LIVROS[b] && c >= 1 && c <= LIVROS[b].c.length) { E.b = b; E.c = c; }
    }
    var f = parseInt(ler("traduzida-app-fonte"), 10);
    if (!TESTE && f >= 14 && f <= 40) raiz.style.setProperty("--fonte", f + "px");
  })();
  var marcados = {};

  function nomeTestamento(b) { return b < N_AT ? "AT" : "NT"; }

  function aviso(txt) {
    var a = $("aviso");
    a.textContent = txt;
    a.classList.add("visivel");
    clearTimeout(aviso.t);
    aviso.t = setTimeout(function () { a.classList.remove("visivel"); }, 1900);
  }

  /* ---------- Mostrar o capítulo ---------- */
  function mostrar() {
    var l = LIVROS[E.b], versos = l.c[E.c - 1];
    marcados = {};
    $("onde").textContent = l.n + " • Capítulo " + E.c;
    $("btnTestamento").textContent = nomeTestamento(E.b);
    $("btnLivro").textContent = l.n;
    $("btnCapitulo").textContent = "Cap. " + E.c;
    $("referencia").textContent = l.n + " " + E.c;
    document.title = l.n + " " + E.c + " | Bíblia Traduzida";
    var caixa = $("texto");
    caixa.textContent = "";
    for (var i = 0; i < versos.length; i++) {
      var p = document.createElement("p");
      p.id = "v" + (i + 1);
      p.setAttribute("data-n", String(i + 1));
      var n = document.createElement("span");
      n.className = "num";
      n.textContent = "[" + (i + 1) + "]";
      p.appendChild(n);
      p.appendChild(document.createTextNode(" "));
      if (versos[i].trim()) {
        p.appendChild(document.createTextNode(versos[i]));
      } else {
        /* Versículo sem texto na fonte (ex.: Lucas 17:36): o número fica, com uma nota (igual ao site). */
        var s = document.createElement("span");
        s.className = "nota";
        s.textContent = "(sem texto neste versículo na fonte)";
        p.appendChild(s);
      }
      caixa.appendChild(p);
    }
    $("btnAnt").disabled = E.b === 0 && E.c === 1;
    $("btnProx").disabled = E.b === LIVROS.length - 1 && E.c === l.c.length;
    $("leitura").scrollTop = 0;
    guardar("traduzida-app-pos", (E.b + 1) + "-" + E.c);
  }
  function abrir(b, c) {
    if (!LIVROS[b] || c < 1 || c > LIVROS[b].c.length) return;
    E.b = b; E.c = c;
    mostrar();
  }
  function proximo() {
    if (E.c < LIVROS[E.b].c.length) abrir(E.b, E.c + 1);
    else if (E.b < LIVROS.length - 1) abrir(E.b + 1, 1);
  }
  function anterior() {
    if (E.c > 1) abrir(E.b, E.c - 1);
    else if (E.b > 0) abrir(E.b - 1, LIVROS[E.b - 1].c.length);
  }

  /* ---------- Letra ---------- */
  function fonteAtual() { return Math.round(parseFloat(getComputedStyle($("texto")).fontSize)) || 18; }
  function mudarFonte(d) {
    var n = Math.max(14, Math.min(40, fonteAtual() + d));
    raiz.style.setProperty("--fonte", n + "px");
    guardar("traduzida-app-fonte", n);
  }

  /* ---------- Cor e modo ---------- */
  function trocarCor() {
    var cor = raiz.getAttribute("data-cor");
    cor = CORES[(CORES.indexOf(cor) + 1) % CORES.length];
    raiz.setAttribute("data-cor", cor);
    guardar("traduzida-app-cor", cor);
    aviso("Cor: " + NOMES_COR[cor]);
  }
  function trocarModo() {
    var modo = raiz.getAttribute("data-modo") === "escuro" ? "claro" : "escuro";
    raiz.setAttribute("data-modo", modo);
    guardar("traduzida-app-modo", modo);
    aviso(modo === "escuro" ? "Modo escuro" : "Modo claro");
  }

  /* ---------- Copiar / Enviar: mesmo texto do site ---------- */
  function montarTexto() {
    var l = LIVROS[E.b];
    var todos = $("texto").querySelectorAll("p[data-n]");
    var lista = [], nums = [];
    for (var i = 0; i < todos.length; i++) {
      var n = todos[i].getAttribute("data-n");
      if (marcados[n]) { lista.push(todos[i]); nums.push(n); }
    }
    if (!lista.length) lista = todos;
    var ref = l.n + " " + E.c + (nums.length ? ":" + nums.join(",") : "");
    var linhas = [];
    for (var j = 0; j < lista.length; j++) linhas.push(lista[j].textContent);
    var url = SITE + l.s + "/" + l.s + E.c + ".html";
    var texto = ref + "\n\n" + linhas.join("\n\n") + "\n\n" + url +
      "\n\n—\nBíblia Traduzida\nTraduzida do inglês (WEB, domínio público) com ajuda de IA\n" +
      "Projeto aberto: https://github.com/RomuloCSR/biblia-traduzida\n" +
      "Doação espontânea para a obra via PIX: 21980934118";
    return { ref: ref, texto: texto, versos: nums.length };
  }
  function paraArea(texto, ok) {
    var app = window.BibliaApp;
    if (app && app.copiar) { app.copiar(texto); aviso(ok); return; }
    function reserva() {
      var t = document.createElement("textarea");
      t.value = texto; t.setAttribute("readonly", "");
      t.style.position = "fixed"; t.style.top = "0"; t.style.opacity = "0";
      document.body.appendChild(t); t.select();
      var deu = false;
      try { deu = document.execCommand("copy"); } catch (e) { deu = false; }
      document.body.removeChild(t);
      aviso(deu ? ok : "Não foi possível copiar");
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(texto).then(function () { aviso(ok); }, reserva);
    } else reserva();
  }
  function copiar() {
    var m = montarTexto();
    paraArea(m.texto, m.versos ? "Versículos copiados" : "Capítulo copiado");
  }
  function enviar() {
    var m = montarTexto();
    var app = window.BibliaApp;
    if (app && app.compartilhar) { app.compartilhar(m.ref + " - Bíblia Traduzida", m.texto); return; }
    if (navigator.share && /Android|iPhone|iPad|Mobile/i.test(navigator.userAgent)) {
      navigator.share({ title: m.ref + " - Bíblia Traduzida", text: m.texto }).catch(function () {});
      return;
    }
    paraArea(m.texto, "Copiado: cole na rede social");
  }

  /* ---------- Painéis ---------- */
  var quemAbriu = null;
  function abertoAgora() { return document.querySelector(".fundo:not([hidden])"); }
  function abrirPainel(id, foco) {
    fecharPaineis(true);
    quemAbriu = document.activeElement;
    $(id).hidden = false;
    var alvo = foco || $(id).querySelector(".atual") || $(id).querySelector("button, a");
    if (alvo) { alvo.focus(); if (alvo.scrollIntoView) alvo.scrollIntoView({ block: "nearest" }); }
  }
  function fecharPaineis(semFoco) {
    var f = abertoAgora();
    if (!f) return false;
    f.hidden = true;
    if (!semFoco && quemAbriu && quemAbriu.focus) quemAbriu.focus();
    return true;
  }
  function painelLivros(at) {
    $("abaAT").setAttribute("aria-pressed", at ? "true" : "false");
    $("abaNT").setAttribute("aria-pressed", at ? "false" : "true");
    var g = $("gradeLivros");
    g.textContent = "";
    var ini = at ? 0 : N_AT, fim = at ? N_AT : LIVROS.length;
    for (var i = ini; i < fim; i++) {
      (function (i) {
        var b = document.createElement("button");
        b.type = "button";
        b.textContent = LIVROS[i].n;
        if (i === E.b) { b.className = "atual"; b.setAttribute("aria-current", "true"); }
        b.onclick = function () {
          if (LIVROS[i].c.length === 1) { fecharPaineis(true); abrir(i, 1); $("btnLivro").focus(); }
          else painelCaps(i);
        };
        g.appendChild(b);
      })(i);
    }
    if ($("painelLivros").hidden) abrirPainel("painelLivros");
  }
  function painelCaps(b) {
    var l = LIVROS[b];
    $("tituloCaps").textContent = l.n;
    var g = $("gradeCaps");
    g.textContent = "";
    for (var c = 1; c <= l.c.length; c++) {
      (function (c) {
        var bt = document.createElement("button");
        bt.type = "button";
        bt.textContent = c;
        bt.setAttribute("aria-label", l.n + " " + c);
        if (b === E.b && c === E.c) { bt.className = "atual"; bt.setAttribute("aria-current", "true"); }
        bt.onclick = function () { fecharPaineis(true); abrir(b, c); $("btnCapitulo").focus(); };
        g.appendChild(bt);
      })(c);
    }
    abrirPainel("painelCaps");
  }

  /* ---------- Botões ---------- */
  $("btnProx").onclick = proximo;
  $("btnAnt").onclick = anterior;
  $("btnMaior").onclick = function () { mudarFonte(2); };
  $("btnMenor").onclick = function () { mudarFonte(-2); };
  $("btnCopiar").onclick = copiar;
  $("btnEnviar").onclick = enviar;
  $("btnCor").onclick = trocarCor;
  $("btnModo").onclick = trocarModo;
  $("btnSobre").onclick = function () { abrirPainel("painelSobre"); };
  $("btnTestamento").onclick = function () { painelLivros(E.b >= N_AT ? false : true); };
  $("btnLivro").onclick = function () { painelLivros(E.b < N_AT); };
  $("btnCapitulo").onclick = function () { painelCaps(E.b); };
  $("abaAT").onclick = function () { painelLivros(true); };
  $("abaNT").onclick = function () { painelLivros(false); };
  var fechar = document.querySelectorAll("[data-fechar]");
  for (var i = 0; i < fechar.length; i++) fechar[i].onclick = function () { fecharPaineis(); };
  var fundos = document.querySelectorAll(".fundo");
  for (var k = 0; k < fundos.length; k++) {
    fundos[k].addEventListener("click", function (e) { if (e.target === this) fecharPaineis(); });
  }

  /* Toque/clique no versículo: marca ou desmarca (para copiar ou enviar só ele) */
  $("texto").addEventListener("click", function (e) {
    if (window.getSelection && String(window.getSelection()).length) return;
    var p = e.target.closest ? e.target.closest("p[data-n]") : null;
    if (!p) return;
    var n = p.getAttribute("data-n");
    if (marcados[n]) { delete marcados[n]; p.classList.remove("marcado"); }
    else { marcados[n] = true; p.classList.add("marcado"); }
  });

  /* Teclado: setas trocam o capítulo; Ctrl + / Ctrl − mudam a letra; Esc fecha o painel */
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { fecharPaineis(); return; }
    if (e.ctrlKey && (e.key === "+" || e.key === "=")) { e.preventDefault(); mudarFonte(2); return; }
    if (e.ctrlKey && (e.key === "-" || e.key === "_")) { e.preventDefault(); mudarFonte(-2); return; }
    if (abertoAgora() || e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === "ArrowRight") { e.preventDefault(); proximo(); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); anterior(); }
  });
  window.addEventListener("wheel", function (e) {
    if (!e.ctrlKey) return;
    e.preventDefault();
    mudarFonte(e.deltaY < 0 ? 2 : -2);
  }, { passive: false });

  /* Deslizar o dedo para o lado troca o capítulo (como nos apps ARC-1911) */
  var toque = null;
  $("leitura").addEventListener("touchstart", function (e) {
    toque = e.touches.length === 1 ? { x: e.touches[0].clientX, y: e.touches[0].clientY } : null;
  }, { passive: true });
  $("leitura").addEventListener("touchend", function (e) {
    if (!toque) return;
    var t = e.changedTouches[0], dx = t.clientX - toque.x, dy = t.clientY - toque.y;
    toque = null;
    if (Math.abs(dx) > 90 && Math.abs(dy) < 60) { if (dx < 0) proximo(); else anterior(); }
  }, { passive: true });

  /* Botão Voltar do Android: fecha o painel aberto; senão o app fecha. */
  window.BibliaVoltar = function () { return fecharPaineis() ? "fechou" : "sair"; };

  /* ---------- Começo ---------- */
  mostrar();
  var mm = param("marcar");
  if (mm) {
    mm.split(",").forEach(function (n) {
      var p = $("v" + n);
      if (p) { marcados[n] = true; p.classList.add("marcado"); }
    });
    var prim = $("texto").querySelector("p.marcado");
    if (prim && prim.scrollIntoView) prim.scrollIntoView({ block: "center" });
  }
  if (param("sobre") === "1") abrirPainel("painelSobre");
  else if (param("livros") === "1") painelLivros(E.b < N_AT);
  else if (param("caps") === "1") painelCaps(E.b);
  if (param("copiar") === "1") {
    /* Só para o teste por script: o texto do Copiar vai para um bloco escondido (lido com --dump-dom). */
    var pre = document.createElement("pre");
    pre.id = "teste-copiar"; pre.hidden = true;
    pre.textContent = encodeURIComponent(montarTexto().texto); /* só ASCII: a saída do Edge não é UTF-8 */
    document.body.appendChild(pre);
  }
})();
