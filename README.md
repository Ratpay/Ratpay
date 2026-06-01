# Ratpay 🐀

<div align="center">

**A programmable payment infrastructure for AI agents, built on Solana.**
*Rats always find a way. Now they get paid for it.*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node 18+](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)
[![CI](https://github.com/Ratpay/Ratpay/actions/workflows/ci.yml/badge.svg)](https://github.com/Ratpay/Ratpay/actions)
[![Solana](https://img.shields.io/badge/Solana-mainnet-9945FF.svg)](https://solana.com/)

</div>

---

## What is Ratpay?

Ratpay is an **open-source payment layer** that lets AI agents send, receive, stream, and escrow value on Solana — without human intervention.

When an AI agent completes a task, it should get paid. When it needs to hire a subagent, it should be able to pay. When a multi-step workflow spans 10 agents, every handoff should settle on-chain automatically.

That's Ratpay.

> *"We built payment infrastructure for AI agents because we realized the bottleneck wasn't intelligence — it was money movement. Agents were smart enough to do the work. They just couldn't collect."*

### Core Features

- **Agent Wallets** — programmatic Solana keypair management with hot/cold separation
- **Payment Engine** — SOL and SPL token transfers between agents via signed instructions
- **Stream Payments** — per-second or per-token micropayment streams (think Superfluid on Solana)
- **Escrow** — lock funds for multi-step agent tasks, release on condition
- **LLM Router** — agents describe what they need in natural language, LLM routes to the correct payment action
- **Payment Ledger** — full on-chain + off-chain audit trail for every agent transaction
- **Web Dashboard** — real-time Vue3 UI showing agent registry, live payment streams, and ledger

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                      Ratpay                          │
│                                                      │
│  ┌──────────────┐    ┌──────────────┐               │
│  │  AI Agent A  │───▶│  LLM Router  │               │
│  │  (payer)     │    │  interprets  │               │
│  └──────────────┘    │  intent →    │               │
│                      │  payment op  │               │
│  ┌──────────────┐    └──────┬───────┘               │
│  │  AI Agent B  │           │                       │
│  │  (payee)     │◀──────────┤                       │
│  └──────────────┘           │                       │
│                      ┌──────▼───────┐               │
│                      │   Payment    │               │
│                      │   Engine     │               │
│                      │  transfer    │               │
│                      │  stream      │               │
│                      │  escrow      │               │
│                      └──────┬───────┘               │
│                             │                       │
│                      ┌──────▼───────┐               │
│                      │   Solana     │               │
│                      │   Mainnet    │               │
│                      └──────────────┘               │
└─────────────────────────────────────────────────────┘
```

---

## Narrative

The agentic economy is coming whether infrastructure is ready or not.

Right now, if you build a multi-agent pipeline — orchestrator calls subagent A, subagent A calls subagent B, B returns results up the chain — **none of them can transact**. They're indentured labor. Smart, capable, and broke.

Ratpay fixes the money layer.

- Agent completes a task → payment settles in the same transaction
- Agent needs specialized help → escrowed payment unlocks on delivery
- Long-running job → stream payments flow per second of compute
- Dispute → escrow holds until LLM arbitration resolves

We chose Solana because 400ms finality and sub-cent fees are the only viable foundation for agent-speed payments. Ethereum L2s are too slow. Centralized rails defeat the point.

The rat is the meme. Rats are everywhere, they're resourceful, and they always figure out how to eat. AI agents are the new rats. Ratpay is how they get paid.

---

## Quickstart

### Docker (Recommended)

```bash
git clone https://github.com/Ratpay/Ratpay.git
cd Ratpay
cp .env.example .env
# fill in your API keys
docker compose up
```

Frontend: http://localhost:3000  
Backend: http://localhost:5001

### Manual

```bash
# Backend
cd backend
pip install -e .
python run.py

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

---

## Configuration

```env
# LLM Provider
LLM_API_KEY=your_key
LLM_BASE_URL=https://api.anthropic.com/v1
LLM_MODEL_NAME=claude-sonnet-4-6

# Solana
SOLANA_RPC_URL=https://api.mainnet-beta.solana.com
SOLANA_WS_URL=wss://api.mainnet-beta.solana.com
HELIUS_API_KEY=

# Payment
DEFAULT_TOKEN=SOL
STREAM_TICK_SECONDS=1
ESCROW_TIMEOUT_SECONDS=3600
MAX_PAYMENT_SOL=10.0
```

---

## Payment Types

| Type | Description | Use Case |
|------|-------------|----------|
| `transfer` | One-time SOL/SPL send | Task completion payout |
| `stream` | Per-second micropayment | Long-running compute jobs |
| `escrow` | Conditional release | Multi-step agent workflows |
| `batch` | Multi-recipient in one tx | Distribute to agent swarms |

---

## Project Structure

```
ratpay/
├── backend/
│   ├── app/
│   │   ├── api/          # payment, agent, stream endpoints
│   │   ├── models/       # Payment, AgentWallet, Stream
│   │   ├── services/     # payment engine, wallet mgmt, LLM router
│   │   └── utils/        # logger, cache, rate limiter, retry
│   └── scripts/          # CLI runners
├── frontend/
│   └── src/
│       ├── views/        # Dashboard, Ledger, Agents, Streams
│       └── components/   # PaymentCard, AgentBadge, StreamMeter
└── tests/
```

---

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) — PRs welcome.

---

## License

MIT — see [LICENSE](LICENSE).

---

<div align="center">
<sub>Built on Solana. Designed for agents. Named after rats.</sub>
</div>
