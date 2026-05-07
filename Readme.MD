# B2B Supplier Risk Intelligence Agent

South African companies sign supply contracts worth millions and do their due diligence by Googling the supplier for an hour. This project automates that. Give it a natural language prompt — "Assess Shoprite Holdings before we sign a R2M supply contract" — and it comes back in ~30 seconds with a structured brief covering recent news, JSE financial signals, CIPC registration status, and a risk score with a clear recommendation.

Built as a portfolio project while learning AI engineering. The interesting part isn't the output, it's how it's wired together under the hood.

---

## How it works

The core idea is an **agentic loop**: the LLM receives your query, figures out which tools it needs to call, calls them one at a time through an MCP server, and synthesises everything into a report. No hardcoded tool order in the orchestration layer — the model decides.

```
Streamlit UI
     │
     ▼
FastAPI  (/assess)
     │
     ▼
Agent loop
     │
     │  LLM (Llama 3.3 70B via Groq)
     │  decides which tools to call and in what order
     │
     └──► MCP Client (stdio transport)
               │
               ▼
          MCP Server (server.py)
          ├── search_company_news()      → NewsAPI
          ├── get_company_registration() → CIPC
          ├── get_financial_signals()    → yfinance / JSE
          └── calculate_risk_score()     → custom scoring logic
               │
               ▼
          synthesised risk brief → back up to Streamlit
```

---

## Stack

- **Groq** — free LLM API, fast inference, supports tool calling
- **MCP (Model Context Protocol)** — tool server the agent connects to at runtime
- **NewsAPI** — recent news + basic negative sentiment flagging
- **yfinance** — JSE-listed company financials (current ratio, D/E, profit margins)
- **CIPC** — registration status (mocked for now, scraper is on the roadmap)
- **FastAPI + Streamlit** — API layer and a simple frontend

---

## Running it locally

You'll need two free API keys — [Groq](https://console.groq.com) and [NewsAPI](https://newsapi.org). Both have free tiers, no card required.

Create a `.env` file in the project root:

```
GROQ_API_KEY=gsk_...
NEWS_API_KEY=...
```

Then start both servers:

```powershell
# terminal 1
cd api
uvicorn main:app --port 8000

# terminal 2
cd frontend
streamlit run app.py
```

Open `localhost:8501` and try something like:

> *Assess Pick n Pay before we sign a R500K distribution agreement*

---

## Risk score breakdown

The composite score runs 0–100:

| Component | Weight |
|-----------|--------|
| Financial health (current ratio, D/E, profit margins) | 45% |
| News sentiment (negative keyword flags) | 35% |
| CIPC registration active | 20% |

A hard 25% penalty applies if more than 3 negative news flags are detected. Above 75 is low risk, 50–74 is medium, below 50 is high.

---

## Why MCP and not LangChain

I could have built this with LangChain in half the time. I didn't because I wanted to actually understand what happens when an LLM calls a tool.

With LangChain you decorate a function and the framework handles everything in the same process — it's convenient but it hides the mechanism. With MCP, the tools live in a **separate server process** with an explicitly declared schema. The agent connects to it as a client, discovers the available tools at runtime, and the LLM gets back raw results it has to reason about itself.

It's more code, but you end up understanding the actual loop: model output → tool call → result injected back into context → next decision. That loop is what production AI systems look like. I wanted to build it from scratch at least once before relying on something that abstracts it away.

As a bonus, the MCP server is model-agnostic — swapping Llama for Claude or GPT-4 means changing one line in the agent, not rewriting the tools.

---

## What's still rough

- CIPC data is mocked. The real thing involves scraping a government portal that wasn't designed to be scraped.
- No caching — repeat queries on the same company hit the APIs fresh every time. Redis would fix this easily.
- The frontend is functional, not polished. It does the job for a demo.
- Financial data only works well for JSE-listed companies. Private companies fall back to a neutral score.

---

## Roadmap

- [ ] Live CIPC scraper
- [ ] PDF export of the risk brief
- [ ] Redis cache for repeat queries
- [ ] Batch mode — assess multiple suppliers at once
- [ ] Scheduled re-assessment with alerts on score drops