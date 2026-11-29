# Crypto Scan

Дашборд крипто-активностей для заробітку (Launchpool, airdrop, квести, торгові змагання тощо) на біржах Binance, Bybit, OKX, Bitget, Gate, MEXC, KuCoin, HTX, BingX. Регіон — Україна.

- `index.html` — статична сторінка, що читає дані з `data/`.
- `data/activities.json` — активності (поля див. нижче).
- `data/scan_log.json` — журнал перевірки бірж.
- `data/meta.json` — час останнього оновлення.

Дані оновлює заплановане завдання Claude двічі на день (08:13 і 20:13 за Києвом): воно комітить нові JSON у `main`, а Render автоматично перевикладає сайт.

Поля `activities.json`: id, bucket (active/rejected), name, platform, type, token, about, start_kyiv, end_kyiv, end_utc, steps, todo_short, reward_short, requirements, pool, estimate, effort, score, risks, region, region_note, status, source, source_url, updated, min_budget_usd, min_budget, budget_tier, budget_note.

Інформація для самостійного рішення, не інвестиційна порада.
