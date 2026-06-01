# Ratpay

## Overview
Programmable payment infrastructure for AI agents, built on Solana.
Transfer, stream, escrow, and batch payments between autonomous agents with LLM-based intent routing.

## Stack
- **Backend**: Python 3.11, Flask 3.0, httpx
- **Frontend**: Vue 3 + Vite, Pinia, Axios
- **AI**: Anthropic Claude (primary), DeepInfra (fallback)
- **Chain**: Solana RPC (Helius preferred)

## Structure
```
backend/app/
  config.py              — env-driven config
  __init__.py            — Flask factory
  api/
    payment.py           — transfer, batch, escrow endpoints
    agent.py             — register, list, LLM route endpoint
    stream.py            — stream CRUD
  models/
    payment.py           — PaymentSummary
  services/
    solana_client.py     — RPC wrapper (balance, tx, slot)
    agent_wallet.py      — in-memory agent registry + wallet mgmt
    payment_engine.py    — core transfer + batch + ledger
    stream_payment.py    — per-second micropayment streams (threaded)
    escrow.py            — conditional escrow lock/release/refund
    llm_router.py        — NL intent → structured payment instruction
  utils/
    logger, cache, rate_limiter, retry, helpers

frontend/src/
  views/Dashboard.vue    — stats + LLM router + recent payments
  views/Agents.vue       — agent registry + registration
  views/Ledger.vue       — full payment ledger table
  views/Streams.vue      — live stream status + cancel

tests/
  test_utils.py
  test_payment_engine.py
  test_escrow.py
```

## API
- `POST /api/payment/transfer` — `{from_agent_id, to_agent_id, amount_sol, memo?}`
- `POST /api/payment/batch` — `{from_agent_id, recipients: [{agent_id, amount_sol}]}`
- `GET  /api/payment/ledger` — `?limit=50&agent_id=`
- `POST /api/payment/escrow` — `{from, to, amount_sol, condition}`
- `POST /api/payment/escrow/:id/release`
- `POST /api/stream/create` — `{from, to, rate_sol_per_second, budget_sol}`
- `POST /api/agent/register` — `{name, description?, tags?}`
- `POST /api/agent/route` — `{intent: string}`

## Dev
```bash
npm run dev          # both servers
pytest tests/ -v     # tests (no API keys needed)
```

## Key patterns
- All services take injected deps (fully testable without network)
- In-memory stores — swap for a real DB (SQLite/Postgres) in prod
- Streams run in daemon threads — one per active stream
- LLM router returns structured JSON — parsed defensively
