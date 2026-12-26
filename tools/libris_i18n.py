#!/usr/bin/env python3
"""Libris en el portafolio (2026-12-26): tagline y descripcion en los 7 idiomas de
src/js/i18n.js (el espanol vive en data.js).

Libris esta EN REVISION en Google Play y Microsoft Store: los textos terminan con
"Próximamente...". Cuando se apruebe hay que reescribir esa frase en los 7 idiomas
ademas de poner los enlaces (data.js: play + msstore) y en la landing.

Idempotente: si ya esta aplicado, no hace nada. Ejecutar desde la raiz del repo:
    python tools/libris_i18n.py
"""
import io
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# (marca en la linea `cats:` del idioma, tagline, descripcion) en el orden de i18n.js
I18N = [
    ("App Store",
     "Read without distractions and listen to your books offline",
     "E-book and document reader for Android and Windows that keeps your library, quotes and "
     "progress only on your devices. Turns any book into an audiobook with offline neural voices "
     "in 9 languages and syncs your phone with your PC over local Wi-Fi, no cloud. Coming soon to "
     "Google Play and the Microsoft Store."),
    ("Boutique d'apps",
     "Lisez sans distractions et écoutez vos livres hors ligne",
     "Lecteur de livres numériques et de documents pour Android et Windows qui garde votre "
     "bibliothèque, vos citations et votre progression uniquement sur vos appareils. Transforme "
     "n'importe quel livre en livre audio grâce à des voix neuronales hors ligne en 9 langues et "
     "synchronise votre téléphone avec votre PC via le Wi-Fi local, sans cloud. Bientôt sur Google "
     "Play et le Microsoft Store."),
    ("Loja de Apps",
     "Leia sem distrações e ouça seus livros sem conexão",
     "Leitor de e-books e documentos para Android e Windows que guarda sua biblioteca, citações e "
     "progresso apenas nos seus dispositivos. Transforma qualquer livro em audiobook com vozes "
     "neurais offline em 9 idiomas e sincroniza seu celular com o PC pela rede Wi-Fi local, sem "
     "nuvem. Em breve no Google Play e na Microsoft Store."),
    ("Магазин приложений",
     "Читайте без отвлечений и слушайте книги офлайн",
     "Ридер электронных книг и документов для Android и Windows, который хранит библиотеку, цитаты "
     "и прогресс только на ваших устройствах. Превращает любую книгу в аудиокнигу офлайн-"
     "нейроголосами на 9 языках и синхронизирует телефон с ПК по локальному Wi-Fi, без облака. "
     "Скоро в Google Play и Microsoft Store."),
    ("应用商店",
     "无干扰阅读，离线畅听",
     "Android 与 Windows 的电子书和文档阅读器：书库、摘录和进度只保存在你的设备上。"
     "端内神经语音离线朗读 9 种语言，把任何书变成有声书，并通过局域 Wi-Fi 在手机与电脑间直接同步，"
     "无需云端。即将上架 Google Play 与 Microsoft Store。"),
    ("アプリストア",
     "集中して読む、オフラインで聴く",
     "AndroidとWindows向けの電子書籍・ドキュメントリーダー。ライブラリ、引用、読書進捗は自分の"
     "デバイスだけに保存されます。端末内のニューラル音声で9言語をオフラインで読み上げ、どんな本も"
     "オーディオブックに。ローカルWi-FiでスマホとPCを直接同期し、クラウドは不要。まもなくGoogle Playと"
     "Microsoft Storeで公開。"),
    ("앱 스토어",
     "방해 없이 읽고, 오프라인으로 듣는 전자책 리더",
     "Android와 Windows용 전자책·문서 리더로, 서재와 인용, 진행 상황을 오직 내 기기에만 저장합니다. "
     "온디바이스 신경망 음성으로 9개 언어를 오프라인으로 읽어 주며 어떤 책도 오디오북으로 만들고, "
     "로컬 Wi-Fi로 휴대폰과 PC를 직접 동기화합니다. 곧 Google Play와 Microsoft Store에 출시."),
]


def main():
    path = "src/js/i18n.js"
    with io.open(path, encoding="utf-8", newline="") as f:
        s = f.read()
    if s.count('"Libris":{') == len(I18N):
        print("i18n: ya aplicado")
        return
    assert '"Libris":{' not in s, "i18n: insercion parcial"
    lines = s.splitlines(keepends=True)
    idx = [i for i, line in enumerate(lines) if line.startswith('  "Enfoca":{')]
    assert len(idx) == len(I18N), "i18n: anclas de Enfoca %d" % len(idx)
    out, prev = [], 0
    for i, (mark, t, d) in zip(idx, I18N):
        cats = [line for line in lines[:i] if line.startswith("cats:{")]
        assert mark in cats[-1], "i18n: idioma inesperado en la linea %d" % (i + 1)
        nl = lines[i][len(lines[i].rstrip("\r\n")):]
        out += lines[prev:i] + ['  "Libris":{t:"%s",d:"%s"},%s' % (t, d, nl)]
        prev = i
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write("".join(out + lines[prev:]))
    print("i18n: Libris anadido a %d idiomas" % len(I18N))


if __name__ == "__main__":
    main()
