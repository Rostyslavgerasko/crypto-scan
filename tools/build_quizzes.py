#!/usr/bin/env python3
"""Будує статичні SEO-сторінки з відповідями й підказками до квізів бірж.

Джерело: data/activities.json (записи, де тип містить Learn / Квіз / Quiz
або назва містить «Word of the Day»). Кожен знайдений квіз зберігається в
data/quizzes_archive.json, тож сторінка залишається в пошуку і після того,
як акція зникла з activities.json.

Опційні поля в записі activities.json, які використовує сторінка:
  quiz_answers: [{"q": "питання", "a": "відповідь", "source": "назва", "source_url": "https://..."}]
  quiz_answers_note: "звідки відповіді й наскільки вони перевірені"
  quiz_facts: ["підказка з навчального матеріалу", ...]
  quick_steps: ["крок", ...]

Результат: quiz/index.html, quiz/<id>.html, sitemap.xml, robots.txt.
Запуск: python3 tools/build_quizzes.py  (з кореня репозиторію)
"""
import datetime as dt
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://crypto-scan-ktyl.onrender.com"
TG = "https://t.me/cryptoscan_ua"
QUIZ_RE = re.compile(r"learn|квіз|quiz|word of the day", re.I)


def esc(s):
    return html.escape(str(s or ""), quote=True)


def slug(s):
    s = re.sub(r"[^a-z0-9-]+", "-", str(s).lower()).strip("-")
    return s or "quiz"


def load(path, default):
    try:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def parse_utc(s):
    try:
        return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None


def is_quiz(a):
    return bool(QUIZ_RE.search(a.get("type", "")) or QUIZ_RE.search(a.get("name", "")))


CSS = """
:root{--bg:#100d1f;--panel:#1d1b2c;--chip:#262338;--plum:#2b2456;--line:#2f2c44;--fg:#ecebf2;--fg2:#d8d6e4;--muted:#a3a1b3;--gold:#ffcf75;--link:#ffb43d;--green:#7fd8a8;--red:#f6a39a;--redbg:#3a1f28;--warmbg:#3a2f1a;color-scheme:dark}
@media (prefers-color-scheme:light){:root{--bg:#faf9f7;--panel:#fff;--chip:#f0ede8;--plum:#efeaf8;--line:#e6e3dd;--fg:#1d1d1b;--fg2:#33322f;--muted:#5f5e5a;--gold:#9a4d00;--link:#9a4d00;--green:#1f7a4d;--red:#b3261e;--redbg:#fbe9e7;--warmbg:#fdf0e1;color-scheme:light}}
@font-face{font-family:"Manrope";src:url("/fonts/manrope.woff") format("woff");font-weight:200 800;font-display:swap}
@font-face{font-family:"Unbounded";src:url("/fonts/unbounded.woff") format("woff");font-weight:200 900;font-display:swap}
*{box-sizing:border-box}html{background:var(--bg)}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 "Manrope",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased}
a{color:var(--link)}
.wrap{max-width:820px;margin:0 auto;padding:32px 16px 48px;display:flex;flex-direction:column;gap:28px}
h1,h2,h3{font-family:"Unbounded","Manrope",system-ui,sans-serif;font-weight:500;margin:0;line-height:1.25}
h1{font-size:26px}h2{font-size:20px}h3{font-size:16px}
.brand{display:flex;align-items:center;gap:12px;text-decoration:none;color:var(--fg);font-weight:700}
.brand img{width:36px;height:36px;border-radius:10px}
.crumbs{font-size:13px;color:var(--muted)}
.card{background:var(--panel);border:1px solid var(--line);border-radius:20px;padding:22px;display:flex;flex-direction:column;gap:12px}
.pills{display:flex;flex-wrap:wrap;gap:8px}
.pill{font-size:12.5px;font-weight:700;padding:4px 10px;border-radius:999px;background:var(--chip);color:var(--fg2)}
.pill.on{color:var(--green)}.pill.off{background:var(--redbg);color:var(--red)}.pill.warn{background:var(--warmbg);color:var(--gold)}
.muted{color:var(--muted)}.small{font-size:13px}
ol,ul{margin:0;padding-left:1.3em}li{margin:4px 0}
.qa{display:flex;flex-direction:column;gap:10px}
.q{font-weight:700}.a{color:var(--gold);font-weight:700}
.tg{display:inline-flex;align-items:center;gap:10px;min-height:48px;padding:0 20px;border-radius:14px;background:var(--plum);color:var(--gold);font-weight:700;text-decoration:none;align-self:flex-start}
.list{display:flex;flex-direction:column;gap:12px}
.item{display:block;text-decoration:none;color:inherit}
.item .card:hover{border-color:var(--gold)}
footer{font-size:13px;color:var(--muted)}
"""

TG_ICON = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"><path d="M21 4L3 11l6 2 2 6 3-4 5 4z"></path><path d="M9 13l12-9"></path></svg>'


def page(title, desc, path, body, jsonld=None):
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    return f"""<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/icons/avatar-512.png">
<meta name="theme-color" content="#100d1f">
<link rel="icon" href="/icons/favicon.svg" type="image/svg+xml">
<style>{CSS}</style>
{ld}
</head>
<body>
<div class="wrap">
<a class="brand" href="/"><img src="/icons/logo.svg" alt="" width="36" height="36">Crypto Scan</a>
{body}
<div class="card">
<h2>Нові квізи й безкоштовні акції — щодня</h2>
<p class="muted">Crypto Scan щодня обходить 9 бірж і публікує в Telegram лише акції з офіційним анонсом: квізи, Launchpool, аірдропи. Без вкладень позначено окремо.</p>
<a class="tg" href="{TG}" target="_blank" rel="noopener">{TG_ICON}Telegram @cryptoscan_ua</a>
</div>
<footer>Підказки взято з навчальних матеріалів бірж і проєктів; відповіді, знайдені в неофіційних джерелах, позначено ⚠️. Біржа може змінити питання — читайте урок перед відповіддю. Ніколи не вводьте seed-фразу і не платіть, щоб «забрати» нагороду. Це інформація для самостійного рішення, а не фінансова порада.</footer>
</div>
</body>
</html>
"""


def status(q, now):
    end = parse_utc(q.get("end_utc"))
    if end and end < now:
        return "off", "Завершено " + esc(q.get("end_kyiv", ""))
    if q.get("bucket") == "rejected" and not end:
        return "off", "Завершено"
    return "on", "Активно до " + esc(q.get("end_kyiv", "—"))


def quiz_page(q, now):
    cls, st = status(q, now)
    name, plat = q.get("name", ""), q.get("platform", "")
    title = f"{name}: відповіді та підказки до квізу ({plat})"
    answers = q.get("quiz_answers") or []
    has_ans = bool(answers)
    desc = (f"{'Відповіді' if has_ans else 'Підказки'} до квізу {name} на {plat}: як пройти, нагорода "
            f"{q.get('reward_short') or q.get('pool', '')}, дедлайн {q.get('end_kyiv', '')}.")[:300]
    pills = f'<span class="pill {cls}">{st}</span><span class="pill">{esc(plat)}</span>'
    if q.get("min_budget") == "Free":
        pills += '<span class="pill on">Без вкладень</span>'
    reg = q.get("region")
    if reg:
        pills += f'<span class="pill {"on" if reg == "так" else "warn"}">Україна: {esc(reg)}</span>'
    steps = q.get("quick_steps") or [s.strip() for s in re.split(r"\s*\d\)\s*", q.get("steps", "")) if s.strip()]
    parts = [f'<p class="crumbs"><a href="/quiz/">Відповіді на квізи</a> › {esc(plat)}</p>',
             f"<h1>{esc(name)}: {'відповіді' if has_ans else 'підказки'} до квізу</h1>",
             f'<div class="pills">{pills}</div>',
             f'<p>{esc(q.get("about", ""))}</p>',
             '<div class="card"><h2>Нагорода й умови</h2>'
             f'<p><b>Пул:</b> {esc(q.get("pool", "невідомо"))}</p>'
             f'<p><b>Вимоги:</b> {esc(q.get("requirements", "невідомо"))}</p>'
             f'<p class="muted small">{esc(q.get("region_note", ""))}</p></div>']
    if steps:
        parts.append('<div class="card"><h2>Як пройти</h2><ol>' + "".join(f"<li>{esc(s)}</li>" for s in steps) + "</ol>"
                     + (f'<a href="{esc(q["quick_link"])}" target="_blank" rel="noopener">{esc(q.get("quick_label", "Відкрити"))}</a>' if q.get("quick_link") else "")
                     + "</div>")
    jsonld = None
    if has_ans:
        rows = []
        for a in answers:
            src = f' <a class="small" href="{esc(a["source_url"])}" target="_blank" rel="noopener nofollow">{esc(a.get("source", "джерело"))}</a>' if a.get("source_url") else ""
            rows.append(f'<div><div class="q">{esc(a.get("q", ""))}</div><div class="a">{esc(a.get("a", ""))}</div>{src}</div>')
        note = q.get("quiz_answers_note") or "⚠️ Відповіді з неофіційних джерел — звіряйте з уроком."
        parts.append(f'<div class="card"><h2>Відповіді</h2><p class="muted small">{esc(note)}</p><div class="qa">{"".join(rows)}</div></div>')
        jsonld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": a.get("q", ""), "acceptedAnswer": {"@type": "Answer", "text": a.get("a", "")}}
            for a in answers if a.get("q") and a.get("a")]}
    else:
        parts.append('<div class="card"><h2>Відповіді</h2><p class="muted">Точних відповідей з надійного джерела поки немає. '
                     'Підказки нижче взято з навчального матеріалу — їх зазвичай достатньо, щоб пройти квіз. '
                     'Сторінка оновлюється разом зі скануванням.</p></div>')
    facts = q.get("quiz_facts") or []
    if facts:
        parts.append('<div class="card"><h2>Підказки з навчального матеріалу</h2><ul>' + "".join(f"<li>{esc(f)}</li>" for f in facts) + "</ul></div>")
    if q.get("source_url"):
        parts.append(f'<p class="small">Офіційне джерело: <a href="{esc(q["source_url"])}" target="_blank" rel="noopener">{esc(q.get("source", "анонс біржі"))}</a> · статус: {esc(q.get("status", ""))} · оновлено {esc(q.get("updated", ""))}</p>')
    return title, desc, "\n".join(parts), jsonld


def card_html(q, now, href):
    cls, st = status(q, now)
    return (f'<a class="item" href="{href}"><div class="card"><div class="pills"><span class="pill {cls}">{st}</span>'
            f'<span class="pill">{esc(q.get("platform", ""))}</span></div><h3>{esc(q.get("name", ""))}</h3>'
            f'<p class="muted small">{esc(q.get("reward_short") or q.get("pool", ""))}</p></div></a>')


def main():
    now = dt.datetime.now(dt.timezone.utc)
    acts = load("data/activities.json", [])
    archive = load("data/quizzes_archive.json", {})
    for a in acts:
        if is_quiz(a) and a.get("id"):
            archive[a["id"]] = {**archive.get(a["id"], {}), **a}
    with open(os.path.join(ROOT, "data/quizzes_archive.json"), "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=1)

    os.makedirs(os.path.join(ROOT, "quiz"), exist_ok=True)
    urls = ["/", "/quiz/", "/quiz/bezkoshtovno.html"]
    quizzes = sorted(archive.values(), key=lambda q: q.get("end_utc", ""), reverse=True)
    active, ended = [], []
    for q in quizzes:
        sid = slug(q["id"])
        title, desc, body, ld = quiz_page(q, now)
        with open(os.path.join(ROOT, "quiz", sid + ".html"), "w", encoding="utf-8") as f:
            f.write(page(title, desc, f"/quiz/{sid}.html", body, ld))
        urls.append(f"/quiz/{sid}.html")
        (active if status(q, now)[0] == "on" else ended).append(card_html(q, now, f"/quiz/{sid}.html"))

    intro = ('<h1>Відповіді на квізи бірж: Learn &amp; Earn, Word of the Day</h1>'
             '<p>Підказки й відповіді до квізів Binance, Bybit, KuCoin, OKX, Bitget, Gate, MEXC, HTX і BingX, '
             'за які біржі дають токени без вкладень. Кожна сторінка — з посиланням на офіційний анонс, '
             'дедлайном і доступністю для України.</p>')
    body = intro + '<h2>Активні квізи</h2><div class="list">' + ("".join(active) or '<p class="muted">Зараз активних квізів немає — нові з\'являються щотижня.</p>') + "</div>"
    if ended:
        body += '<h2>Завершені</h2><div class="list">' + "".join(ended) + "</div>"
    body += ('<div class="card"><h2>Як працюють квізи на біржах</h2>'
             '<p><b>Що це.</b> Біржа дає короткий урок про новий проєкт, після нього — кілька питань. '
             'За правильні відповіді нараховує невелику кількість токенів. Зазвичай потрібен KYC, а пул часто розподіляють «хто перший».</p>'
             '<p><b>Де брати відповіді.</b> Майже всі відповіді є в самому уроці — читайте його уважно. '
             'Підказки на цих сторінках взято з навчальних матеріалів біржі й проєкту.</p>'
             '<p><b>Як не потрапити на скам.</b> Справжній квіз відкривається лише в застосунку чи на сайті біржі. '
             'Якщо просять seed-фразу, підключити гаманець на сторонньому сайті чи заплатити за «розблокування» — це шахрайство.</p></div>')
    with open(os.path.join(ROOT, "quiz", "index.html"), "w", encoding="utf-8") as f:
        f.write(page("Відповіді на квізи бірж — Binance, Bybit, KuCoin Learn & Earn | Crypto Scan",
                     "Відповіді й підказки до квізів Learn & Earn і Word of the Day на Binance, Bybit, KuCoin, OKX та інших біржах. Дедлайни, нагороди, доступність для України.",
                     "/quiz/", body))

    # Сторінка «без вкладень»: усі активні Free-акції одним списком
    free = [a for a in acts if a.get("bucket") == "active" and a.get("min_budget_usd") == 0
            and "🚩" not in a.get("status", "") and a.get("region") != "ні"
            and (parse_utc(a.get("end_utc")) or now) >= now]
    free.sort(key=lambda a: a.get("end_utc") or "9999")
    quiz_ids = {q["id"] for q in quizzes}
    items = []
    for a in free:
        steps = "".join(f"<li>{esc(x)}</li>" for x in a.get("quick_steps") or [])
        reg = a.get("region")
        hint = f'<a href="/quiz/{slug(a["id"])}.html">Підказки до квізу</a> · ' if a["id"] in quiz_ids else ""
        items.append(
            f'<div class="card"><div class="pills"><span class="pill on">До {esc(a.get("end_kyiv") or "невідомо")}</span>'
            f'<span class="pill">{esc(a.get("platform"))}</span>'
            f'<span class="pill {"on" if reg == "так" else "warn"}">Україна: {esc(reg or "неясно")}</span></div>'
            f'<h3>{esc(a.get("name"))}</h3><p class="muted">{esc(a.get("reward_short") or a.get("pool"))}</p>'
            + (f"<ol>{steps}</ol>" if steps else "")
            + f'<p class="small">{hint}<a href="{esc(a.get("source_url"))}" target="_blank" rel="noopener">Офіційний анонс</a></p></div>')
    fbody = ('<h1>Крипта без вкладень: активні акції бірж</h1>'
             '<p>Аірдропи, квізи Learn &amp; Earn і завдання криптобірж, у яких можна взяти участь без депозиту. '
             'Час — за Києвом. Нагороди зазвичай невеликі, а пул часто діє за принципом «хто перший».</p>'
             '<div class="list">' + ("".join(items) or '<p class="muted">Зараз активних акцій без вкладень немає.</p>') + "</div>")
    with open(os.path.join(ROOT, "quiz", "bezkoshtovno.html"), "w", encoding="utf-8") as f:
        f.write(page("Безкоштовна крипта без вкладень: аірдропи й акції бірж для України | Crypto Scan",
                     "Активні аірдропи, квізи й завдання криптобірж без депозиту: кроки, дедлайни за Києвом, доступність для України, офіційні анонси.",
                     "/quiz/bezkoshtovno.html", fbody))

    today = now.date().isoformat()
    sm = "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>" for u in urls)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(f"quiz pages: {len(quizzes)} (active {len(active)}, ended {len(ended)})")


if __name__ == "__main__":
    main()
