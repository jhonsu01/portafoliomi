#!/usr/bin/env python3
"""Libris publicado en Google Play y Microsoft Store (2026-12-27).

1. Landing /libris/: sustituye el estado "En revision" por las fichas reales de las
   dos tiendas (insignia de la barra, hero, tarjetas de precios, FAQ y CTA final) y
   pone el precio de Libris Pro.
2. Legales de /libris/: la compra de Libris Pro ya se procesa en las DOS tiendas
   (Google Play Billing en Android, Microsoft Store en Windows) -> se ajustan las
   frases que decian "exclusivamente Google Play" y la fecha de actualizacion.
3. Portafolio: data.js anade play + msstore a Libris y cambia el periodo de Sunsam;
   i18n.js reescribe la frase "proximamente" en los 7 idiomas y anade el periodo
   traducido de Sunsam y de YouTube (exp[i].p); app.js lee ese periodo; index.html
   sube el cache-buster.

Idempotente: lo ya aplicado se salta. Ejecutar desde la raiz del repo:
    python tools/libris_publish.py
"""
import io
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PLAY = "https://play.google.com/store/apps/details?id=com.jhonsu01.libris"
MS = "https://apps.microsoft.com/store/detail/9P6LNJ4VZG2J?cid=DevShareMCLPCS"
PRICE = "$10.99 USD"
_EXT = 'target="_blank" rel="noopener"'


def read(path):
    with io.open(path, encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def swap(s, old, new, n, where):
    assert s.count(old) == n, "%s: esperaba %d veces, hay %d: %s" % (where, n, s.count(old), old[:70])
    return s.replace(old, new)


# ---------------------------------------------------------------- landing ---
TWO_STORES = ('<a href="%s" class="btn btn-%s" %s>📱 Google Play →</a>'
              '<a href="%s" class="btn btn-%s" %s>🖥️ Microsoft Store →</a>')
SUBS = [
    ("Próximamente en Google Play y Microsoft Store.",
     "Ya disponible en Google Play y Microsoft Store.", 1),
    ('<span class="badge-review"><span class="dot"></span> En revisión en las tiendas</span>',
     '<a href="%s" class="badge-play" %s>Ya disponible en Google Play</a>' % (PLAY, _EXT), 1),
    ("Android y Windows · 100% local · En revisión en las tiendas",
     "Android y Windows · 100% local · Ya disponible en Google Play y Microsoft Store", 1),
    ('<button class="btn btn-primary" disabled>📱 Próximamente en Google Play</button>',
     '<a href="%s" class="btn btn-primary" %s>📱 Descargar en Google Play →</a>' % (PLAY, _EXT), 2),
    ('<button class="btn btn-marca" disabled>🖥️ Próximamente en Microsoft Store</button>',
     '<a href="%s" class="btn btn-marca" %s>🖥️ Descargar en Microsoft Store →</a>' % (MS, _EXT), 2),
    ('<div class="btn-block"><button class="btn btn-ghost" disabled>Descargar gratis · Próximamente</button></div>',
     '<div class="btn-block">' + TWO_STORES % (PLAY, "ghost", _EXT, MS, "ghost", _EXT) + "</div>", 1),
    ('<div class="btn-block"><button class="btn btn-marca" disabled>Próximamente en las tiendas</button></div>',
     '<div class="btn-block">' + TWO_STORES % (PLAY, "marca", _EXT, MS, "marca", _EXT) + "</div>", 1),
    ('<div class="price-amt">Pago único<small> vitalicio</small></div>',
     '<div class="price-amt">%s<small> · pago único vitalicio</small></div>' % PRICE, 1),
    ('<div class="price-sub">Licencia de por vida · sin suscripciones</div>',
     '<div class="price-sub">Licencia de por vida · se desbloquea dentro de la app</div>', 1),
    ("<li>Restaurable con tu cuenta de Google Play</li>",
     "<li>Restaurable con tu cuenta de Google Play o de Microsoft</li>", 1),
    ("Compra gestionada por Google Play Billing en Android · Pago único · Sin caducidad",
     "Compra gestionada por Google Play Billing (Android) o Microsoft Store (Windows) · Pago único · Sin caducidad", 1),
    ("al validar la compra en Google Play. Tus libros nunca se suben.",
     "al validar la compra en Google Play o Microsoft Store. Tus libros nunca se suben.", 1),
    ("<strong>pago único vitalicio</strong> sin suscripciones ni renovaciones, gestionado por "
     "Google Play Billing en Android y restaurable con tu cuenta de Google. Consulta la sección de",
     "<strong>pago único vitalicio de %s</strong>, sin suscripciones ni renovaciones: se compra desde la "
     "propia app mediante Google Play Billing (Android) o Microsoft Store (Windows) y queda asociado a "
     "tu cuenta. Consulta la sección de" % PRICE, 1),
    ('<details class="q"><summary>¿Cuándo estará disponible?</summary><div class="a">Libris está '
     '<strong>en revisión en Google Play y en Microsoft Store</strong>. En cuanto se apruebe, los enlaces '
     'de descarga se publicarán en esta misma página.</div></details>',
     '<details class="q"><summary>¿Dónde la descargo?</summary><div class="a">Ya está disponible en '
     '<a href="%s" %s>Google Play</a> (Android) y en <a href="%s" %s>Microsoft Store</a> (Windows). '
     'La descarga es gratuita; si quieres más, Libris Pro se desbloquea desde Ajustes dentro de la app.'
     "</div></details>" % (PLAY, _EXT, MS, _EXT), 1),
    ("<p>Libris llegará pronto a Google Play y Microsoft Store, para Android y Windows.</p>",
     "<p>Libris ya está en Google Play y Microsoft Store, para Android y Windows. Descárgala gratis y "
     "desbloquea Libris Pro cuando quieras.</p>", 1),
    (".btn-block{display:flex;justify-content:center}",
     ".btn-block{display:flex;justify-content:center;gap:10px;flex-wrap:wrap}", 1),
]
NEW_CSS = {
    ".badge-review{": ".badge-play{display:inline-flex;align-items:center;gap:7px;padding:7px 14px;"
                       "border-radius:var(--radio-b);background:var(--bronce);color:var(--papel);"
                       "font-size:12.5px;font-weight:500;white-space:nowrap;flex-shrink:0;transition:.2s}",
    ".badge-review .dot{": ".badge-play:hover{background:var(--bronce-hover)}",
}


def landing():
    path = "src/libris/index.html"
    s = read(path)
    if "En revisión en las tiendas" not in s:
        print("landing: ya aplicado")
        return
    for old, new, n in SUBS:
        s = swap(s, old, new, n, "landing")
    out, replaced = [], set()
    for line in s.splitlines(keepends=True):
        body, nl = line.rstrip("\r\n"), line[len(line.rstrip("\r\n")):]  # final de linea ORIGINAL
        if body.startswith(".btn[disabled]{"):
            continue  # regla que solo servia al estado "en revision"
        for prefix, css in NEW_CSS.items():
            if body.startswith(prefix):
                replaced.add(prefix)
                body = css
        out.append(body + nl)
    assert replaced == set(NEW_CSS), "landing: no se reemplazaron las reglas CSS %s" % replaced
    s = "".join(out)
    # Guardas del CSS: cada regla nueva queda sola en su linea y el bloque conserva el balance de llaves.
    # (Un descarte anterior dejo restos de la linea vieja y anulo el @media que oculta el menu en movil.)
    for css in NEW_CSS.values():
        at = s.find(css)
        assert at >= 0 and s[at + len(css)] in "\r\n", "landing: regla CSS con restos: %s" % css[:30]
    style = s[s.index("<style>"):s.index("</style>")]
    assert style.count("{") == style.count("}"), "landing: llaves CSS desbalanceadas %d/%d" % (
        style.count("{"), style.count("}"))
    assert "@media(max-width:820px){.nav-links{display:none}}" in s, "landing: falta el @media del menu"
    for marker in ("Próximamente", "revisión", "disabled", "badge-review", "llegará"):
        assert marker not in s, "landing: quedo rastro de %r" % marker
    n_play = sum(n * new.count(PLAY) for _, new, n in SUBS)
    n_ms = sum(n * new.count(MS) for _, new, n in SUBS)
    assert (s.count(PLAY), s.count(MS)) == (n_play, n_ms), "landing: enlaces %d/%d, esperaba %d/%d" % (
        s.count(PLAY), s.count(MS), n_play, n_ms)
    assert s.count(PRICE) == 2, "landing: el precio aparece %d veces" % s.count(PRICE)
    write(path, s)
    print("landing: %d enlaces a Play, %d a Microsoft Store, precio %s, 0 rastros de 'en revision'" % (
        n_play, n_ms, PRICE))


# ---------------------------------------------------------------- legales ---
# La compra de Pro ya existe en las dos tiendas (Windows: complemento libris_pro_unlock
# de Microsoft Store, consultado desde la app con la cuenta de Microsoft).
LEGAL = [
    ("src/libris/privacy.html", [
        ("<strong>Compras integradas en Google Play (Android):</strong>", "<strong>Compras integradas en las tiendas de aplicaciones:</strong>"),
        ("la transacción es procesada exclusivamente por <strong>Google Play Billing</strong>.",
         "la transacción es procesada exclusivamente por la tienda correspondiente: <strong>Google Play "
         "Billing</strong> en Android o <strong>Microsoft Store</strong> en Windows."),
        ("únicamente recibe de Google Play la confirmación del estado de compra",
         "únicamente recibe de la tienda la confirmación del estado de compra"),
        ("la validación de compras en Google Play y la sincronización",
         "la validación de compras en Google Play y Microsoft Store y la sincronización"),
        ("<strong>26 de diciembre de 2026</strong>", "<strong>27 de diciembre de 2026</strong>"),
    ]),
    ("src/libris/privacy-en.html", [
        ("<strong>Google Play in-app purchases (Android):</strong>", "<strong>In-app purchases from the app stores:</strong>"),
        ("the transaction is processed exclusively by <strong>Google Play Billing</strong>.",
         "the transaction is processed exclusively by the corresponding store: <strong>Google Play "
         "Billing</strong> on Android or the <strong>Microsoft Store</strong> on Windows."),
        ("it only receives purchase-status confirmation from Google Play in order to enable the Pro plan",
         "it only receives purchase-status confirmation from the store in order to enable the Pro plan"),
        ("purchase validation in Google Play, and direct sync",
         "purchase validation in Google Play and the Microsoft Store, and direct sync"),
        ("<strong>December 26, 2026</strong>", "<strong>December 27, 2026</strong>"),
    ]),
    ("src/libris/terms.html", [
        ("<strong>Libris Pro (Pago Único Vitalicio):</strong> en Android, puedes adquirir opcionalmente",
         "<strong>Libris Pro (Pago Único Vitalicio):</strong> puedes adquirir opcionalmente"),
        ("<strong>pago único</strong> procesado exclusivamente a través de <strong>Google Play Billing</strong> (no es una suscripción recurrente).",
         "<strong>pago único</strong> procesado a través de la tienda correspondiente: <strong>Google Play "
         "Billing</strong> en Android o <strong>Microsoft Store</strong> en Windows (no es una suscripción recurrente)."),
        ("se rigen por las políticas y mecanismos oficiales de Google Play.</li>",
         "se rigen por las políticas y mecanismos oficiales de Google Play o de Microsoft Store, según la "
         "tienda en la que se haya realizado la compra.</li>"),
        ("<strong>Restauración de compras:</strong> puedes restaurar tu compra de Libris Pro en otros "
         "dispositivos Android vinculados a la misma cuenta de Google mediante el botón "
         "<em>Restaurar compra</em> en Ajustes.</li>",
         "<strong>Restauración de compras:</strong> en Android, puedes restaurar tu compra de Libris Pro en "
         "otros dispositivos vinculados a la misma cuenta de Google mediante el botón "
         "<em>Restaurar compra</em> en Ajustes; en Windows, la compra se reconoce automáticamente al usar "
         "la aplicación con la misma cuenta de Microsoft.</li>"),
        ("<strong>26 de diciembre de 2026</strong>", "<strong>27 de diciembre de 2026</strong>"),
    ]),
    ("src/libris/terms-en.html", [
        ("<strong>Libris Pro (One-Time Lifetime Purchase):</strong> on Android, you may optionally purchase",
         "<strong>Libris Pro (One-Time Lifetime Purchase):</strong> you may optionally purchase"),
        ("<strong>one-time payment</strong> processed exclusively by <strong>Google Play Billing</strong> (it is not a recurring subscription).",
         "<strong>one-time payment</strong> processed by the corresponding store: <strong>Google Play "
         "Billing</strong> on Android or the <strong>Microsoft Store</strong> on Windows (it is not a recurring subscription)."),
        ("are governed by the official Google Play policies and mechanisms.</li>",
         "are governed by the official policies and mechanisms of Google Play or the Microsoft Store, "
         "depending on the store where the purchase was made.</li>"),
        ("<strong>Purchase restoration:</strong> you can restore your Libris Pro purchase on other Android "
         "devices linked to the same Google account using the <em>Restore purchase</em> button in Settings.</li>",
         "<strong>Purchase restoration:</strong> on Android, you can restore your Libris Pro purchase on "
         "other devices linked to the same Google account using the <em>Restore purchase</em> button in "
         "Settings; on Windows, the purchase is recognized automatically when you use the app with the "
         "same Microsoft account.</li>"),
        ("<strong>December 26, 2026</strong>", "<strong>December 27, 2026</strong>"),
    ]),
]


def legal():
    for path, subs in LEGAL:
        s = read(path)
        if subs[0][1] in s:
            print("legal: ya aplicado ->", path)
            continue
        for old, new in subs:
            s = swap(s, old, new, 1, path)
        assert "exclusivamente por <strong>Google Play Billing</strong>" not in s
        assert "processed exclusively by <strong>Google Play Billing</strong>" not in s
        write(path, s)
        print("legal: %d ajustes ->" % len(subs), path)


# --------------------------------------------------------- portafolio: data ---
SUNSAM_OLD, SUNSAM_NEW = "2026 — 8 meses", "2026 — 1 año"


def data():
    path = "src/js/data.js"
    s = read(path)
    if 'play: "%s"' % PLAY in s:
        print("data: ya aplicado")
        return
    nl = "\r\n" if "\r\n" in s else "\n"
    head = '    name: "Libris",' + nl + '    site: "https://serviciosconiabyjhonsu.com/libris/",' + nl
    s = swap(s, head,
             '    name: "Libris",' + nl + '    play: "%s",' % PLAY + nl + '    msstore: "%s",' % MS + nl
             + '    site: "https://serviciosconiabyjhonsu.com/libris/",' + nl, 1, "data.js: encabezado")
    s = swap(s, "Próximamente en Google Play y Microsoft Store.\"",
             "Disponible en Google Play y Microsoft Store.\"", 1, "data.js: descripcion")
    s = swap(s, 'period: "%s"' % SUNSAM_OLD, 'period: "%s"' % SUNSAM_NEW, 1, "data.js: periodo Sunsam")
    write(path, s)
    print("data: Libris con play + msstore, periodo Sunsam ->", SUNSAM_NEW)


# ---------------------------------------------------------- portafolio: i18n ---
# (frase final "proximamente" -> publicada) en el orden de los idiomas de i18n.js
TAIL = [
    ("Coming soon to Google Play and the Microsoft Store.",
     "Now available on Google Play and the Microsoft Store."),
    ("Bientôt sur Google Play et le Microsoft Store.",
     "Désormais disponible sur Google Play et le Microsoft Store."),
    ("Em breve no Google Play e na Microsoft Store.",
     "Já disponível no Google Play e na Microsoft Store."),
    ("Скоро в Google Play и Microsoft Store.",
     "Уже доступно в Google Play и Microsoft Store."),
    ("即将上架 Google Play 与 Microsoft Store。",
     "现已上架 Google Play 与 Microsoft Store。"),
    ("まもなくGoogle PlayとMicrosoft Storeで公開。",
     "Google PlayとMicrosoft Storeで公開中。"),
    ("곧 Google Play와 Microsoft Store에 출시.",
     "현재 Google Play와 Microsoft Store에서 이용할 수 있습니다."),
]
# periodo traducido por idioma: (puesto 0 Sunsam, puesto 3 YouTube "2016 — Actualidad")
PERIODS = [
    ("Senior AI Applications Developer", "2026 — 1 year", "Tech Content Creator", "2016 — Present"),
    ("Développeur senior d'applications IA", "2026 — 1 an", "Créateur de contenu tech", "2016 — Aujourd'hui"),
    ("Desenvolvedor Sênior de Aplicações de IA", "2026 — 1 ano", "Criador de Conteúdo Tecnológico", "2016 — Atualmente"),
    ("Senior-разработчик ИИ-приложений", "2026 — 1 год", "Техноблогер", "2016 — настоящее время"),
    ("高级 AI 应用开发者", "2026 — 1 年", "科技内容创作者", "2016 — 至今"),
    ("シニアAIアプリケーション開発者", "2026 — 1年", "テックコンテンツクリエイター", "2016 — 現在"),
    ("시니어 AI 애플리케이션 개발자", "2026 — 1년", "테크 콘텐츠 크리에이터", "2016 — 현재"),
]


def i18n():
    path = "src/js/i18n.js"
    s = read(path)
    assert '"Libris":{' in s, "i18n: falta tools/libris_i18n.py"
    if all(new in s for _, new in TAIL):
        print("i18n: ya aplicado")
        return
    for old, new in TAIL:
        s = swap(s, old, new, 1, "i18n.js: frase Libris")
    pairs = [(r, p) for quad in PERIODS for (r, p) in ((quad[0], quad[1]), (quad[2], quad[3]))]
    for role, period in pairs:
        s = swap(s, '{r:"%s",d:' % role, '{r:"%s",p:"%s",d:' % (role, period), 1, "i18n.js: periodo")
    assert s.count(',p:"2026 — 1') == len(PERIODS), "i18n: periodos de Sunsam %d" % s.count(',p:"2026 — 1')
    assert s.count('p:"2016 — ') == len(PERIODS), "i18n: periodos de YouTube %d" % s.count('p:"2016 — ')
    write(path, s)
    print("i18n: Libris publicado y periodos traducidos en %d idiomas" % len(TAIL))


# --------------------------------------------------------------- portafolio ---
def app():
    path = "src/js/app.js"
    s = read(path)
    old = '<span class="tl-period">${esc(e.period)}</span>'
    new = "<span class=\"tl-period\">${esc(trEx(i,'p',e.period))}</span>"
    if new in s:
        print("app: ya aplicado")
        return
    write(path, swap(s, old, new, 1, "app.js: periodo"))
    print("app: el periodo de experiencia usa la traduccion exp[i].p cuando existe")


def cache():
    path = "src/index.html"
    s = read(path)
    if "?v=058" in s:
        print("cache: ya aplicado")
        return
    write(path, swap(s, "?v=057", "?v=058", 5, "index.html: cache-buster"))
    print("cache: v057 -> v058")


if __name__ == "__main__":
    landing()
    legal()
    data()
    i18n()
    app()
    cache()
