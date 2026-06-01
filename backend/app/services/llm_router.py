from dataclasses import dataclass
from typing import Optional

import httpx

from app.config import Config
from app.utils.logger import get_logger
from app.utils.retry import retry
from app.utils.rate_limiter import llm_limiter
from app.utils.helpers import trim_context

logger = get_logger(__name__)

SYSTEM_PROMPT = """You are Ratpay — the payment routing layer for an AI agent economy on Solana.

When an AI agent describes what it wants to do with money, you parse that intent and return a structured payment instruction.

You understand:
- transfer: one-time SOL/SPL payment from one agent to another
- stream: continuous per-second micropayment for ongoing work
- escrow: hold funds until a condition is met
- batch: split payment across multiple agents

Always respond in this exact JSON format (no other text):
{
  "action": "transfer|stream|escrow|batch",
  "from_agent": "<name or id>",
  "to_agent": "<name or id>",
  "amount_sol": <number>,
  "token": "SOL|USDC|USDT",
  "memo": "<short description>",
  "confidence": <0.0-1.0>,
  "reason": "<one sentence explaining your interpretation>"
}

For batch, to_agent is a list of objects: [{"agent": "name", "amount_sol": X}]
If the intent is unclear, set action to "unknown" and explain in reason."""


@dataclass
class RoutedPayment:
    action: str
    from_agent: str
    to_agent: str | list
    amount_sol: float
    token: str
    memo: str
    confidence: float
    reason: str
    raw: str


class LLMRouter:
    def __init__(self, config: type = Config):
        self._api_key = config.LLM_API_KEY
        self._base_url = config.LLM_BASE_URL.rstrip("/")
        self._model = config.LLM_MODEL_NAME
        self._http = httpx.Client(timeout=30.0)

    def close(self) -> None:
        self._http.close()

    @retry(max_attempts=3, delay=2.0, backoff=2.0)
    def route(self, intent: str, context: Optional[str] = None) -> RoutedPayment:
        llm_limiter.acquire()
        user_msg = f"Parse this payment intent:\n\n{trim_context(intent)}"
        if context:
            user_msg += f"\n\nContext:\n{trim_context(context, max_tokens=1000)}"

        is_anthropic = "anthropic" in self._base_url

        if is_anthropic:
            payload = {
                "model": self._model,
                "max_tokens": 400,
                "system": SYSTEM_PROMPT,
                "messages": [{"role": "user", "content": user_msg}],
            }
            headers = {
                "x-api-key": self._api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            }
            resp = self._http.post(f"{self._base_url}/messages", headers=headers, json=payload)
        else:
            payload = {
                "model": self._model,
                "max_tokens": 400,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_msg},
                ],
            }
            headers = {"Authorization": f"Bearer {self._api_key}", "content-type": "application/json"}
            resp = self._http.post(f"{self._base_url}/chat/completions", headers=headers, json=payload)

        resp.raise_for_status()
        data = resp.json()
        raw = data["content"][0]["text"] if is_anthropic else data["choices"][0]["message"]["content"]
        return self._parse(raw)

    def _parse(self, raw: str) -> RoutedPayment:
        import json
        try:
            start = raw.find("{")
            end = raw.rfind("}") + 1
            parsed = json.loads(raw[start:end])
            return RoutedPayment(
                action=parsed.get("action", "unknown"),
                from_agent=parsed.get("from_agent", ""),
                to_agent=parsed.get("to_agent", ""),
                amount_sol=float(parsed.get("amount_sol", 0)),
                token=parsed.get("token", "SOL"),
                memo=parsed.get("memo", ""),
                confidence=float(parsed.get("confidence", 0)),
                reason=parsed.get("reason", ""),
                raw=raw,
            )
        except Exception as e:
            logger.warning(f"LLM router parse failed: {e}")
            return RoutedPayment(
                action="unknown", from_agent="", to_agent="",
                amount_sol=0.0, token="SOL", memo="", confidence=0.0,
                reason=f"Parse error: {e}", raw=raw,
            )
