/* Bíblia Traduzida (apps 1.0): aplica a cor (Padrão, Azul, Vinho, Verde) e o modo (claro/escuro)
   antes de desenhar a tela (evita piscar). Igual ao tema.js do Quiz Bíblico.
   Ordem: ?cor=... e ?tema=... na URL (só testes e capturas) > escolha guardada > Padrão / modo do aparelho. */
(function () {
  "use strict";
  var CORES = ["padrao", "azul", "vinho", "verde"];
  function ler(k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } }
  var raiz = document.documentElement;

  var m = /[?&]tema=(claro|escuro)/.exec(location.search);
  var modo = m ? m[1] : ler("traduzida-app-modo");
  if (modo !== "claro" && modo !== "escuro") {
    modo = (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) ? "escuro" : "claro";
  }
  var c = /[?&]cor=(padrao|azul|vinho|verde)/.exec(location.search);
  var cor = c ? c[1] : ler("traduzida-app-cor");
  if (CORES.indexOf(cor) < 0) cor = "padrao";

  raiz.setAttribute("data-modo", modo);
  raiz.setAttribute("data-cor", cor);
  raiz.className += " js";
})();
