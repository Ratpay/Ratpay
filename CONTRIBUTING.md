# Contributing to Ratpay

PRs welcome.

## Setup

```bash
git clone https://github.com/Ratpay/Ratpay.git
cd Ratpay
cp .env.example .env
npm run setup
```

## Tests

```bash
pytest tests/ -v
```

All tests are mocked — no API keys or Solana RPC needed.

## Branch naming

- `feature/your-feature`
- `hotfix/bug-description`
- `chore/task-name`

## Commits

Conventional Commits: `feat:`, `fix:`, `chore:`, `docs:`

## What we want

- Real Solana keypair generation (solders-based)
- Actual on-chain transfer instructions
- Persistent DB backend (SQLite or Postgres)
- WebSocket live stream updates
- SPL token support beyond SOL/USDC
- LLM arbitration for disputed escrows
