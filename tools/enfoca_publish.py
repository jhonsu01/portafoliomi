#!/usr/bin/env python3
"""Enfoca publicado en Google Play (2026-12-23).

1. Landing /enfoca/: sustituye el estado "En revision" por la ficha real de Play
   (insignia de la barra, hero, tarjetas de precios, FAQ y CTA final).
2. Portafolio: anade tagline y descripcion de Enfoca a los 7 idiomas de
   src/js/i18n.js (el espanol vive en data.js).

Idempotente: lo ya aplicado se salta. Ejecutar desde la raiz del repo:
    python tools/enfoca_publish.py
"""
import io
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PLAY = "https://play.google.com/store/apps/details?id=com.jhonsu01.enfoca"
_EXT = 'target="_blank" rel="noopener"'


def read(path):
    with io.open(path, encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


# ---------------------------------------------------------------- landing ---
SUBS = [
    # (texto original, texto nuevo, veces que debe aparecer)
    ('sin suscripciones. Próximamente en Google Play.">',
     'sin suscripciones. Ya disponible en Google Play.">', 1),
    ('.badge-review{display:inline-flex;align-items:center;gap:7px;padding:7px 14px;border-radius:var(--radio-b);'
     'background:var(--hundido);border:1px solid var(--borde-s);color:var(--apagado);font-size:12.5px;font-weight:500}',
     '.badge-play{display:inline-flex;align-items:center;gap:7px;padding:7px 14px;border-radius:var(--radio-b);'
     'background:var(--bronce);color:var(--papel);font-size:12.5px;font-weight:500}', 1),
    ('<span class="badge-review"><span class="dot"></span> En revisión en Google Play</span>',
     '<a href="%s" class="badge-play" %s>📱 Disponible en Google Play</a>' % (PLAY, _EXT), 1),
    ('App Android · 100% local · En revisión en Google Play',
     'App Android · 100% local · Ya disponible en Google Play', 1),
    ('<button class="btn btn-primary" disabled>📱 Próximamente en Google Play</button>',
     '<a href="%s" class="btn btn-primary" %s>Descargar en Google Play →</a>' % (PLAY, _EXT), 2),
    ('<button class="btn btn-ghost" disabled>Descargar gratis · Próximamente</button>',
     '<a href="%s" class="btn btn-ghost" %s>Descargar gratis</a>' % (PLAY, _EXT), 1),
    ('<button class="btn btn-marca" disabled>Conseguirla en Google Play · Próximamente</button>',
     '<a href="%s" class="btn btn-marca" %s>Conseguirla en Google Play</a>' % (PLAY, _EXT), 1),
    ('<summary>¿Cuándo estará disponible?</summary><div class="a">Enfoca está <strong>en revisión en Google Play</strong>'
     ' en este momento. Cuando se apruebe, la ficha de descarga se publicará en esta misma página.</div>',
     '<summary>¿Dónde descargo la app?</summary><div class="a">Ya está disponible y aprobada en Google Play: '
     '<a href="%s" %s>ficha de Enfoca en Google Play</a>. La descarga y el plan gratuito no cuestan nada; '
     'Enfoca Pro se desbloquea desde la propia app cuando quieras.</div>' % (PLAY, _EXT), 1),
    ('<p>Enfoca llegará pronto a Google Play. Vuelve cuando se publique o escríbenos para saber más.</p>',
     '<p>Enfoca ya está disponible en Google Play. Descarga la versión gratis y desbloquea Enfoca Pro cuando quieras.</p>', 1),
]

def obsolete_css(line):
    """Regla CSS que solo servia al estado "en revision": .btn[disabled] o .badge-review."""
    s = line.strip()
    return s.startswith(".badge-review") or (s.startswith(".btn") and "[disabled]" in s)


def landing():
    path = "src/enfoca/index.html"
    s = read(path)
    if "En revisión en Google Play" not in s:
        print("landing: ya aplicado")
        return
    for old, new, n in SUBS:
        assert s.count(old) == n, "landing: esperaba %d veces: %s" % (n, old[:60])
        s = s.replace(old, new)
    kept, dropped = [], []
    for line in s.splitlines(keepends=True):
        if obsolete_css(line):
            dropped.append(line.strip())
        else:
            kept.append(line)
    assert all(rule.startswith(".") for rule in dropped), "landing: se colaria una linea que no es CSS"
    assert any(rule.startswith(".badge-review .dot") for rule in dropped), "landing: falta .badge-review .dot"
    assert sum("[disabled]" in rule for rule in dropped) >= 2, "landing: reglas [disabled] %d" % len(dropped)
    s = "".join(kept)
    for marker in ("Próximamente", "revisión", "disabled", "badge-review"):
        assert marker not in s, "landing: quedo rastro de %r" % marker
    assert s.count(PLAY) == 6, "landing: enlaces a Play %d" % s.count(PLAY)
    write(path, s)
    print("landing: 6 enlaces a Play, 0 rastros de 'en revision'")


# ------------------------------------------------------ i18n del portafolio ---
# (marca en la linea `cats:` del idioma, tagline, descripcion) en el orden de i18n.js
I18N = [
    ("App Store",
     "Block the apps that distract you and protect your focus time",
     "App on Google Play that blocks distracting apps in real time: one-tap Quick Block, schedule-based profiles "
     "and an anti-evasion Strict Mode protected by your phone's fingerprint. 100% local: no accounts, no ads, "
     "no subscriptions."),
    ("Boutique d'apps",
     "Bloquez les apps qui vous distraient et protégez votre temps de concentration",
     "App sur Google Play qui bloque en temps réel les applications distrayantes : blocage rapide en un geste, "
     "profils par horaire et Mode Strict anti-contournement protégé par l'empreinte du téléphone. 100 % local : "
     "pas de compte, pas de publicité, pas d'abonnement."),
    ("Loja de Apps",
     "Bloqueie os apps que distraem você e proteja seu tempo de foco",
     "App no Google Play que bloqueia aplicativos que distraem em tempo real: bloqueio rápido com um toque, "
     "perfis por horário e Modo Estrito anti-evasão protegido pela digital do telefone. 100% local: sem contas, "
     "sem anúncios e sem assinaturas."),
    ("Магазин приложений",
     "Блокирует отвлекающие приложения и защищает время концентрации",
     "Приложение в Google Play, которое блокирует отвлекающие приложения в реальном времени: быстрая блокировка "
     "одним касанием, профили по расписанию и строгий режим с защитой от обхода по отпечатку телефона. "
     "На 100 % локально: без аккаунтов, рекламы и подписок."),
    ("应用商店",
     "屏蔽让你分心的应用，守护你的专注时间",
     "已上架 Google Play：实时拦截让你分心的应用，支持一键快速屏蔽、按时间段配置规则、防逃避的严格模式，"
     "并由手机指纹保护。完全本地运行：无账号、无广告、无订阅。"),
    ("アプリストア",
     "邪魔なアプリをブロックし、集中の時間を守る",
     "Google Play公開中。注意を散らすアプリをリアルタイムでブロック：ワンタップのクイックブロック、"
     "時間帯ごとのプロファイル、端末の指紋で守る回避防止の厳格モード。完全ローカル：アカウント・広告・"
     "サブスクなし。"),
    ("앱 스토어",
     "방해 앱을 차단해 집중 시간을 지켜주는 블로커",
     "Google Play 출시. 집중을 흐트러뜨리는 앱을 실시간으로 차단합니다: 원터치 퀵 블록, 시간대별 프로필, "
     "휴대폰 지문으로 보호되는 회피 방지 엄격 모드. 100% 온디바이스: 계정도 광고도 구독도 없습니다."),
]


def portfolio_i18n():
    path = "src/js/i18n.js"
    s = read(path)
    if s.count('"Enfoca":{') == len(I18N):
        print("i18n: ya aplicado")
        return
    assert '"Enfoca":{' not in s, "i18n: insercion parcial"
    lines = s.splitlines(keepends=True)
    idx = [i for i, line in enumerate(lines) if line.startswith('  "SafeVault":{')]
    assert len(idx) == len(I18N), "i18n: anclas de SafeVault %d" % len(idx)
    out, prev = [], 0
    for i, (mark, t, d) in zip(idx, I18N):
        cats = [line for line in lines[:i] if line.startswith("cats:{")]
        assert mark in cats[-1], "i18n: idioma inesperado en la linea %d" % (i + 1)
        nl = lines[i][len(lines[i].rstrip("\r\n")):]
        out += lines[prev:i] + ['  "Enfoca":{t:"%s",d:"%s"},%s' % (t, d, nl)]
        prev = i
    write(path, "".join(out + lines[prev:]))
    print("i18n: Enfoca anadido a %d idiomas" % len(I18N))


if __name__ == "__main__":
    landing()
    portfolio_i18n()
