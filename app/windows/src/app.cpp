/* =============================================================================
- PROJETO: Bíblia Traduzida — Aplicativo para Windows 1.0
- OBJETIVO: Janela do Windows (WebView2) que abre a tela única do leitor (ui\index.html).
-           Estrutura copiada do Quiz Bíblico para Windows (que veio do App Windows ARC-1911), sem kernel.
- AUTOR: Romulo CSR (GitHub: RomuloCSR)
- COMPILAR: powershell -ExecutionPolicy Bypass -File compilar.ps1
- =============================================================================
 */

#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif

#include <windows.h>
#include <shellapi.h>
#include <string>
#include <cwchar>
#include <cwctype>
#include "WebView2.h"

static HWND g_janela = nullptr;
static ICoreWebView2Controller *g_controller = nullptr;
static ICoreWebView2 *g_webview = nullptr;
static std::wstring g_pasta_exe;
static std::wstring g_pasta_dados;
/* Só para testes e capturas: "BibliaTraduzida.exe ?cap=43-3&tema=escuro" abre direto nessa tela.
   Aceita apenas '#' ou '?' seguidos de letras, números e - _ = & / . : , */
static std::wstring g_sufixo;

static const wchar_t *TITULO_JANELA = L"Bíblia Traduzida";
/* A pasta ui\ é servida neste endereço local (não sai para a internet). Endereço fixo:
   o localStorage (último capítulo, letra, cor e modo) fica guardado entre uma abertura e outra. */
static const wchar_t *HOST = L"traduzida.local";
static const wchar_t *URL_INICIO = L"https://traduzida.local/index.html";

static std::wstring pasta_do_exe(void) {
    wchar_t caminho[MAX_PATH * 4];
    DWORD n = GetModuleFileNameW(nullptr, caminho, (DWORD)(sizeof(caminho) / sizeof(caminho[0])));
    std::wstring s(caminho, n);
    size_t barra = s.find_last_of(L"\\/");
    return barra == std::wstring::npos ? L"." : s.substr(0, barra);
}

static bool comeca(const std::wstring &s, const wchar_t *p) { return s.rfind(p, 0) == 0; }

/* Links externos (GitHub e site, no Sobre) abrem no navegador do computador. Só http e https. */
static void abrir_no_navegador(const std::wstring &url) {
    if (comeca(url, L"https://") || comeca(url, L"http://"))
        ShellExecuteW(g_janela, L"open", url.c_str(), nullptr, nullptr, SW_SHOWNORMAL);
}

static bool endereco_do_leitor(const std::wstring &url) {
    return comeca(url, L"https://traduzida.local/") || comeca(url, L"about:");
}

template <class I>
struct Retorno : public I {
    ULONG refs = 1;
    virtual ~Retorno() {}
    ULONG STDMETHODCALLTYPE AddRef() override { return ++refs; }
    ULONG STDMETHODCALLTYPE Release() override {
        ULONG r = --refs;
        if (r == 0) delete this;
        return r;
    }
    HRESULT STDMETHODCALLTYPE QueryInterface(REFIID, void **saida) override {
        *saida = this;
        AddRef();
        return S_OK;
    }
};

static void erro_fatal(const wchar_t *texto) {
    MessageBoxW(g_janela, texto, TITULO_JANELA, MB_ICONERROR | MB_OK);
    PostQuitMessage(1);
}

/* target=_blank (Abrir GitHub, site): abre fora, nunca numa janela nova do WebView2 */
struct RetornoJanelaNova : Retorno<ICoreWebView2NewWindowRequestedEventHandler> {
    HRESULT STDMETHODCALLTYPE Invoke(ICoreWebView2 *, ICoreWebView2NewWindowRequestedEventArgs *args) override {
        LPWSTR uri = nullptr;
        if (SUCCEEDED(args->get_Uri(&uri)) && uri) {
            abrir_no_navegador(uri);
            CoTaskMemFree(uri);
        }
        args->put_Handled(TRUE);
        return S_OK;
    }
};

/* Qualquer navegação para fora do leitor é cancelada e vai para o navegador */
struct RetornoNavegacao : Retorno<ICoreWebView2NavigationStartingEventHandler> {
    HRESULT STDMETHODCALLTYPE Invoke(ICoreWebView2 *, ICoreWebView2NavigationStartingEventArgs *args) override {
        LPWSTR uri = nullptr;
        if (SUCCEEDED(args->get_Uri(&uri)) && uri) {
            std::wstring u(uri);
            CoTaskMemFree(uri);
            if (!endereco_do_leitor(u)) {
                args->put_Cancel(TRUE);
                abrir_no_navegador(u);
            }
        }
        return S_OK;
    }
};

static void ajustar_tamanho(void) {
    if (!g_controller) return;
    RECT r;
    GetClientRect(g_janela, &r);
    g_controller->put_Bounds(r);
}

struct RetornoControlador : Retorno<ICoreWebView2CreateCoreWebView2ControllerCompletedHandler> {
    HRESULT STDMETHODCALLTYPE Invoke(HRESULT hr, ICoreWebView2Controller *controller) override {
        if (FAILED(hr) || !controller) {
            erro_fatal(L"Não foi possível abrir a tela da Bíblia (WebView2).");
            return S_OK;
        }
        g_controller = controller;
        g_controller->AddRef();
        g_controller->get_CoreWebView2(&g_webview);

        ICoreWebView2Settings *cfg = nullptr;
        if (SUCCEEDED(g_webview->get_Settings(&cfg)) && cfg) {
            cfg->put_AreDevToolsEnabled(FALSE);
            cfg->put_IsStatusBarEnabled(FALSE);
            cfg->put_AreDefaultContextMenusEnabled(FALSE);
            cfg->Release();
        }

        if (GetFileAttributesW((g_pasta_exe + L"\\ui\\index.html").c_str()) == INVALID_FILE_ATTRIBUTES) {
            erro_fatal(L"Arquivo ui\\index.html não encontrado ao lado do BibliaTraduzida.exe.");
            return S_OK;
        }

        ICoreWebView2_3 *wv3 = nullptr;
        if (FAILED(g_webview->QueryInterface(IID_ICoreWebView2_3, (void **)&wv3)) || !wv3) {
            erro_fatal(L"O WebView2 deste computador é antigo. Atualize o \"Microsoft Edge WebView2 Runtime\".");
            return S_OK;
        }
        wv3->SetVirtualHostNameToFolderMapping(HOST, (g_pasta_exe + L"\\ui").c_str(),
                                               COREWEBVIEW2_HOST_RESOURCE_ACCESS_KIND_DENY_CORS);
        wv3->Release();

        EventRegistrationToken t1, t2;
        RetornoJanelaNova *rj = new RetornoJanelaNova();
        g_webview->add_NewWindowRequested(rj, &t1);
        rj->Release();
        RetornoNavegacao *rn = new RetornoNavegacao();
        g_webview->add_NavigationStarting(rn, &t2);
        rn->Release();

        ajustar_tamanho();
        g_webview->Navigate((std::wstring(URL_INICIO) + g_sufixo).c_str());
        return S_OK;
    }
};

struct RetornoAmbiente : Retorno<ICoreWebView2CreateCoreWebView2EnvironmentCompletedHandler> {
    HRESULT STDMETHODCALLTYPE Invoke(HRESULT hr, ICoreWebView2Environment *ambiente) override {
        if (FAILED(hr) || !ambiente) {
            erro_fatal(L"O WebView2 da Microsoft não foi encontrado.\n\n"
                       L"Ele já vem no Windows 10 e 11. Se faltar, instale o\n"
                       L"\"Microsoft Edge WebView2 Runtime\" no site da Microsoft.");
            return S_OK;
        }
        RetornoControlador *rc = new RetornoControlador();
        ambiente->CreateCoreWebView2Controller(g_janela, rc);
        rc->Release();
        return S_OK;
    }
};

typedef HRESULT(STDAPICALLTYPE *CriarAmbienteFn)(PCWSTR, PCWSTR, ICoreWebView2EnvironmentOptions *,
                                                 ICoreWebView2CreateCoreWebView2EnvironmentCompletedHandler *);

static bool iniciar_webview(void) {
    HMODULE dll = LoadLibraryW((g_pasta_exe + L"\\WebView2Loader.dll").c_str());
    if (!dll) {
        erro_fatal(L"Arquivo WebView2Loader.dll não encontrado ao lado do BibliaTraduzida.exe.");
        return false;
    }
    CriarAmbienteFn criar = (CriarAmbienteFn)(void *)GetProcAddress(dll, "CreateCoreWebView2EnvironmentWithOptions");
    if (!criar) {
        erro_fatal(L"WebView2Loader.dll inválido.");
        return false;
    }
    RetornoAmbiente *ra = new RetornoAmbiente();
    HRESULT hr = criar(nullptr, g_pasta_dados.c_str(), nullptr, ra);
    ra->Release();
    if (FAILED(hr)) {
        erro_fatal(L"O WebView2 da Microsoft não foi encontrado.\n\n"
                   L"Instale o \"Microsoft Edge WebView2 Runtime\" no site da Microsoft.");
        return false;
    }
    return true;
}

static LRESULT CALLBACK proc_janela(HWND h, UINT m, WPARAM w, LPARAM l) {
    switch (m) {
        case WM_SIZE:
            ajustar_tamanho();
            return 0;
        case WM_DPICHANGED: {
            RECT *r = (RECT *)l;
            SetWindowPos(h, nullptr, r->left, r->top, r->right - r->left, r->bottom - r->top,
                         SWP_NOZORDER | SWP_NOACTIVATE);
            return 0;
        }
        case WM_GETMINMAXINFO: {
            MINMAXINFO *mm = (MINMAXINFO *)l;
            mm->ptMinTrackSize.x = 360;
            mm->ptMinTrackSize.y = 520;
            return 0;
        }
        case WM_DESTROY:
            if (g_controller) { g_controller->Close(); g_controller->Release(); g_controller = nullptr; }
            if (g_webview) { g_webview->Release(); g_webview = nullptr; }
            PostQuitMessage(0);
            return 0;
    }
    return DefWindowProcW(h, m, w, l);
}

/* Barra de título na cor do topo (#2C3E50) com letras brancas (Windows 11). */
static void pintar_barra_de_titulo(HWND h) {
    typedef HRESULT(WINAPI *FnDwm)(HWND, DWORD, LPCVOID, DWORD);
    HMODULE dwm = LoadLibraryW(L"dwmapi.dll");
    FnDwm f = dwm ? (FnDwm)(void *)GetProcAddress(dwm, "DwmSetWindowAttribute") : nullptr;
    if (!f) return;
    COLORREF fundo = RGB(0x2C, 0x3E, 0x50), letra = RGB(0xFF, 0xFF, 0xFF);
    f(h, 35 /* DWMWA_CAPTION_COLOR */, &fundo, sizeof(fundo));
    f(h, 36 /* DWMWA_TEXT_COLOR */, &letra, sizeof(letra));
}

/* Dados do WebView2 (localStorage: último capítulo, letra, cor e modo) em %LOCALAPPDATA%\BibliaTraduzida.
   Se não der, ficam na pasta "dados" ao lado do BibliaTraduzida.exe. */
static std::wstring escolher_pasta_dados(void) {
    wchar_t local[MAX_PATH];
    DWORD n = GetEnvironmentVariableW(L"LOCALAPPDATA", local, MAX_PATH);
    if (n > 0 && n < MAX_PATH) {
        std::wstring p = std::wstring(local) + L"\\BibliaTraduzida";
        CreateDirectoryW(p.c_str(), nullptr);
        if (GetFileAttributesW(p.c_str()) != INVALID_FILE_ATTRIBUTES) return p;
    }
    std::wstring portatil = g_pasta_exe + L"\\dados";
    CreateDirectoryW(portatil.c_str(), nullptr);
    return portatil;
}

static void ativar_dpi(void) {
    typedef BOOL(WINAPI *FnDpi)(HANDLE);
    HMODULE u = GetModuleHandleW(L"user32.dll");
    FnDpi f = u ? (FnDpi)(void *)GetProcAddress(u, "SetProcessDpiAwarenessContext") : nullptr;
    if (f) f((HANDLE)-4); /* DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 */
}

static std::wstring sufixo_seguro(const wchar_t *cmd) {
    if (!cmd) return L"";
    std::wstring s(cmd);
    while (!s.empty() && (s.front() == L' ' || s.front() == L'"')) s.erase(0, 1);
    while (!s.empty() && (s.back() == L' ' || s.back() == L'"')) s.pop_back();
    if (s.empty() || (s[0] != L'#' && s[0] != L'?')) return L"";
    for (wchar_t c : s)
        if (!(iswalnum(c) || wcschr(L"#?-_=&/.:,", c))) return L"";
    return s;
}

int WINAPI wWinMain(HINSTANCE inst, HINSTANCE, PWSTR cmd, int mostrar) {
    g_sufixo = sufixo_seguro(cmd);
    ativar_dpi();
    CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED);

    g_pasta_exe = pasta_do_exe();
    g_pasta_dados = escolher_pasta_dados();

    WNDCLASSEXW wc = {};
    wc.cbSize = sizeof(wc);
    wc.lpfnWndProc = proc_janela;
    wc.hInstance = inst;
    wc.hCursor = LoadCursor(nullptr, IDC_ARROW);
    wc.hIcon = LoadIconW(inst, L"ICONE");
    wc.hIconSm = LoadIconW(inst, L"ICONE");
    wc.hbrBackground = CreateSolidBrush(RGB(0x2C, 0x3E, 0x50));
    wc.lpszClassName = L"BibliaTraduzidaApp";
    RegisterClassExW(&wc);

    /* 960 x 860 (em pixels de 96 dpi), centralizada e sem passar da área útil da tela */
    UINT dpi = 96;
    HDC dc = GetDC(nullptr);
    if (dc) { dpi = (UINT)GetDeviceCaps(dc, LOGPIXELSX); ReleaseDC(nullptr, dc); }
    RECT area;
    SystemParametersInfoW(SPI_GETWORKAREA, 0, &area, 0);
    int area_l = area.right - area.left, area_a = area.bottom - area.top;
    int larg = MulDiv(960, (int)dpi, 96), alt = MulDiv(860, (int)dpi, 96);
    if (larg > area_l) larg = area_l;
    if (alt > area_a) alt = area_a;
    int x = area.left + (area_l - larg) / 2, y = area.top + (area_a - alt) / 2;

    g_janela = CreateWindowExW(0, wc.lpszClassName, TITULO_JANELA, WS_OVERLAPPEDWINDOW,
                               x, y, larg, alt, nullptr, nullptr, inst, nullptr);
    pintar_barra_de_titulo(g_janela);
    ShowWindow(g_janela, mostrar);
    UpdateWindow(g_janela);

    if (!iniciar_webview()) {
        CoUninitialize();
        return 1;
    }

    MSG msg;
    while (GetMessageW(&msg, nullptr, 0, 0) > 0) {
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
    CoUninitialize();
    return (int)msg.wParam;
}
