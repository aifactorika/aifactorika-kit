# AI FACTORIKA Kit - Open B2B AI Architecture, GEO/MCP Raw HTML Scanner & Free Auditor Skill (#77)

Open-source starter kit by **AI FACTORIKA** for founders, COOs, and engineering leads who want real, deterministic AI operations and live AI-search visibility (`GEO` + `MCP`) instead of toy demos.

- Interactive map of **243 live business processes**:
  - RU: https://aifactorika.ru/map-full/
  - Global (EN): https://aifactorika.com/map-full/
- Live GEO/MCP Kit page: https://aifactorika.ru/kit/
- AI Storefront MCP SaaS (`0 ₽` LLM token cost for store owners): https://aifactorika.ru/mcp-saas/

---

## What's Inside (3 Ready Tools)

### 1. Free Skill #77: GEO + Operations Leak Auditor ([`SKILL.md`](./SKILL.md))
Audits any B2B website in 60 seconds across **6 GEO criteria** (`0-100`), generates a starter `/llms.txt`, designs a 3-file public GitHub GEO blueprint, and surfaces Top-3 operational leaks (forgotten CRM deals, unheard sales calls, manual primary document verification).

**Quick install:**
- **Antigravity / Claude Code:** copy [`SKILL.md`](./SKILL.md) into `.claude/skills/aifactorika-geo-ops-auditor/SKILL.md` (or your global skills folder) and run:
  `Проведи GEO и операционный аудит сайта https://your-domain.com`
- **ChatGPT / Projects:** attach [`SKILL.md`](./SKILL.md) and send your domain + team size.

### 2. Zero-Dependency Raw HTML GEO/MCP Scanner ([`scripts/check_raw_html_geo.py`](./scripts/check_raw_html_geo.py))
Checks what AI bots (`GPTBot`, `ClaudeBot`, `PerplexityBot`, `OAI-SearchBot`) actually see in raw HTML (`Option+Command+U` without JS) plus `/robots.txt`, `/llms.txt`, `/llms-full.txt`, `/.well-known/mcp.json`, `/mcp`, `JSON-LD`, `H1`, and open price signals.

```bash
python3 scripts/check_raw_html_geo.py https://your-domain.com
python3 scripts/check_raw_html_geo.py https://your-domain.com --json
```

### 3. 20 B2B Visibility Test Prompts ([`prompts/20_geo_visibility_prompts.md`](./prompts/20_geo_visibility_prompts.md))
Ready 40-point scorecard to test how `ChatGPT`, `Claude`, `Perplexity`, and `Алиса AI` recommend (or skip) your company across 20 real B2B procurement scenarios.

---

## Core Production Modules Architecture (Reference Specs)

| Module | Business Problem Solved | Deterministic Guardrail |
|---|---|---|
| **Sales Call Auditor (`#7 Pro`)** | 90%+ of sales calls never reviewed by management | Rubric-based scoring + automatic follow-up task in CRM |
| **Chat-to-CRM Dispatcher (`#24 + #28`)** | Managers hate filling CRM forms; forgotten deals cut net profit | Voice/text in messenger -> structured CRM update via 1 service token |
| **Primary Document Verifier** | Manual invoice/contract checks eat 200+ hrs/mo | Deterministic field/tax/sum check; human approves exceptions only |
| **Live Process Map & `/mcp`** | Fragmented knowledge and invisible catalogs in AI search | Read-only structured endpoints (`0 ₽` token spend on the merchant side) |

---

## License & Usage
MIT License. Free to use and adapt. Financial and time estimates produced by the skill are indicative calculations, not guaranteed outcomes.
