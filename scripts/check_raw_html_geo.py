#!/usr/bin/env python3
"""
AI FACTORIKA - GEO / MCP Raw HTML Scanner (Lead Magnet Kit 'GEO')
Zero external dependencies (Python 3.9+ stdlib only).

Checks what AI crawlers (GPTBot, ClaudeBot, PerplexityBot, YandexBot) actually see
in raw HTML (Option+Command+U without JS rendering) plus /robots.txt, /llms.txt,
/llms-full.txt, /.well-known/mcp.json, /mcp, JSON-LD, H1, and open pricing signals.

Usage:
  python3 check_raw_html_geo.py https://aifactorika.ru
  python3 check_raw_html_geo.py waymorr.ru --json
"""

from __future__ import annotations

import argparse
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import urljoin, urlparse

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
CTX = ssl.create_default_context()


def fetch(url: str, timeout: float = 10.0) -> tuple[int, str, float, dict[str, str]]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/json,text/plain,*/*"})
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as resp:
            raw = resp.read(512_000)
            elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
            text = raw.decode("utf-8", errors="replace")
            headers = {k.lower(): v for k, v in resp.headers.items()}
            return resp.status, text, elapsed_ms, headers
    except urllib.error.HTTPError as e:
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
        body = ""
        try:
            body = e.read(65_536).decode("utf-8", errors="replace")
        except Exception:
            pass
        return e.code, body, elapsed_ms, dict(e.headers.items()) if e.headers else {}
    except Exception as e:
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
        return 0, str(e), elapsed_ms, {}


def check_robots_allow(robots_txt: str, bot: str) -> str:
    if not robots_txt:
        return "missing"
    lines = [l.split("#", 1)[0].strip() for l in robots_txt.splitlines()]
    active = False
    for line in lines:
        if not line or ":" not in line:
            continue
        k, v = [x.strip() for x in line.split(":", 1)]
        kl = k.lower()
        if kl == "user-agent":
            active = v.lower() == bot.lower() or v == "*"
        elif active and kl == "disallow" and v == "/":
            return "blocked"
    return "allowed"


def audit(raw_target: str) -> dict:
    target = raw_target.strip()
    if not target.startswith(("http://", "https://")):
        target = "https://" + target
    parsed = urlparse(target)
    base = f"{parsed.scheme}://{parsed.netloc}/"

    code_home, html, ttfb_ms, _ = fetch(base)
    code_robots, robots_txt, _, _ = fetch(urljoin(base, "/robots.txt"))
    code_llms, llms_txt, _, _ = fetch(urljoin(base, "/llms.txt"))
    code_llms_full, llms_full_txt, _, _ = fetch(urljoin(base, "/llms-full.txt"))
    code_mcp_wk, mcp_wk_txt, _, _ = fetch(urljoin(base, "/.well-known/mcp.json"))
    code_mcp, mcp_txt, _, _ = fetch(urljoin(base, "/mcp"))
    code_sitemap, _, _, _ = fetch(urljoin(base, "/sitemap.xml"))

    h1_matches = [re.sub(r"<[^>]+>", "", m).strip() for m in re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.I | re.S)]
    h1_non_empty = [h for h in h1_matches if h]
    title_m = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else ""
    json_ld_blocks = re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.I | re.S)
    has_viewport = bool(re.search(r'<meta[^>]+name=["\']viewport["\']', html, re.I))
    has_tg = bool(re.search(r"t\.me/|telegram\.me/", html, re.I))
    has_open_price = bool(re.search(r"(\d[\d\s]{2,}\s*(₽|руб|RUB|USD|\$))|\"price\"\s*:", html, re.I))
    has_hidden_price = bool(re.search(r"по запросу|узнать цену|запросить цену", html, re.I))
    spa_empty_shell = len(re.sub(r"<[^>]+>", "", html).strip()) < 350 and code_home == 200

    robots_bots = {
        bot: check_robots_allow(robots_txt if code_robots == 200 else "", bot)
        for bot in ("GPTBot", "ClaudeBot", "PerplexityBot", "OAI-SearchBot")
    }

    ai_vis = 0
    if code_llms == 200 and len(llms_txt.strip()) > 80:
        ai_vis += 7
    if code_llms_full == 200 and len(llms_full_txt.strip()) > 200:
        ai_vis += 3
    if (code_mcp_wk == 200 and "{" in mcp_wk_txt) or code_mcp in (200, 405):
        ai_vis += 7
    if all(v != "blocked" for v in robots_bots.values()):
        ai_vis += 4
    if json_ld_blocks:
        ai_vis += 4

    catalog = 0
    if code_sitemap == 200:
        catalog += 8
    if has_open_price:
        catalog += 10
    if not spa_empty_shell and len(html) > 2000:
        catalog += 7

    conversion = 0
    if re.search(r"tel:|mailto:", html, re.I):
        conversion += 10
    if has_tg:
        conversion += 8
    if re.search(r"<form\b", html, re.I):
        conversion += 7

    tech = 0
    if parsed.scheme == "https" and code_home == 200:
        tech += 8
    if 0 < ttfb_ms <= 1200:
        tech += 7
    elif 0 < ttfb_ms <= 2200:
        tech += 4
    if has_viewport:
        tech += 5
    if h1_non_empty:
        tech += 5

    total = ai_vis + catalog + conversion + tech
    gaps = []
    if code_llms != 200:
        gaps.append("Нет /llms.txt (ИИ не получает структурированный паспорт компании)")
    if code_mcp_wk != 200 and code_mcp not in (200, 405):
        gaps.append("Нет активного /mcp или /.well-known/mcp.json (нет живых цен/остатков/приёма заявок из ИИ)")
    if not json_ld_blocks:
        gaps.append("Нет разметки JSON-LD (Organization / Product / Offer)")
    if not h1_non_empty:
        gaps.append("Пустой или отсутствует H1 в сыром HTML")
    if spa_empty_shell:
        gaps.append("Сырой HTML почти пустой (JS-only SPA без SSR - часть ИИ-ботов видит белый лист)")
    if has_hidden_price and not has_open_price:
        gaps.append("Цены скрыты за «по запросу» - ИИ пропускает сайт при сравнении бюджетов")
    if not has_tg:
        gaps.append("На главной не найдена ссылка Telegram для быстрого B2B-контакта")

    return {
        "domain": parsed.netloc,
        "base_url": base,
        "score_total": total,
        "axes": {
            "ai_visibility": ai_vis,
            "catalog_and_prices": catalog,
            "conversion_channels": conversion,
            "tech_and_raw_html": tech,
        },
        "signals": {
            "home_http": code_home,
            "ttfb_ms": ttfb_ms,
            "title": title[:120],
            "h1_count": len(h1_non_empty),
            "h1_first": h1_non_empty[0][:100] if h1_non_empty else None,
            "json_ld_blocks": len(json_ld_blocks),
            "llms_txt_http": code_llms,
            "llms_txt_bytes": len(llms_txt.encode("utf-8")) if code_llms == 200 else 0,
            "llms_full_http": code_llms_full,
            "mcp_well_known_http": code_mcp_wk,
            "mcp_endpoint_http": code_mcp,
            "sitemap_http": code_sitemap,
            "robots_bots": robots_bots,
            "open_price_detected": has_open_price,
            "hidden_price_text_detected": has_hidden_price,
            "telegram_detected": has_tg,
            "spa_empty_shell": spa_empty_shell,
        },
        "gaps": gaps,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Проверка видимости сайта для ChatGPT / Claude / Perplexity по сырому HTML")
    ap.add_argument("url", help="Домен или URL (например, waymorr.ru)")
    ap.add_argument("--json", action="store_true", help="Вывести результат в JSON")
    args = ap.parse_args()

    res = audit(args.url)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    s = res["signals"]
    a = res["axes"]
    print(f"=== GEO / MCP RAW HTML AUDIT: {res['domain']} ===")
    print(f"Итоговый индекс: {res['score_total']}/100")
    print(f"  - ИИ-видимость (llms.txt, MCP, robots, JSON-LD): {a['ai_visibility']}/25")
    print(f"  - Каталог и открытые цены в сыром HTML:          {a['catalog_and_prices']}/25")
    print(f"  - Конверсия и быстрые каналы (формы, tel, TG):   {a['conversion_channels']}/25")
    print(f"  - Техника (HTTPS, TTFB, viewport, H1):           {a['tech_and_raw_html']}/25")
    print("")
    print(f"HTTP={s['home_http']} | TTFB={s['ttfb_ms']} мс | H1={s['h1_first'] or 'ПУСТО'}")
    print(f"/llms.txt={s['llms_txt_http']} ({s['llms_txt_bytes']} байт) | /llms-full.txt={s['llms_full_http']} | /mcp={s['mcp_endpoint_http']} | /.well-known/mcp.json={s['mcp_well_known_http']}")
    print(f"JSON-LD блоков={s['json_ld_blocks']} | Открытые цены={s['open_price_detected']} | Telegram={s['telegram_detected']} | SPA-пустышка={s['spa_empty_shell']}")
    print("robots.txt:", ", ".join(f"{k}={v}" for k, v in s["robots_bots"].items()))
    if res["gaps"]:
        print("\nНайденные разрывы:")
        for i, g in enumerate(res["gaps"], 1):
            print(f"  {i}. {g}")
    else:
        print("\nКритичных разрывов по базовому чек-листу не найдено.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
