import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # LLM
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "https://api.anthropic.com/v1")
    LLM_MODEL_NAME: str = os.getenv("LLM_MODEL_NAME", "claude-sonnet-4-6")

    DEEPINFRA_API_KEY: str = os.getenv("DEEPINFRA_API_KEY", "")
    DEEPINFRA_BASE_URL: str = os.getenv("DEEPINFRA_BASE_URL", "https://api.deepinfra.com/v1/openai")
    DEEPINFRA_MODEL_NAME: str = os.getenv("DEEPINFRA_MODEL_NAME", "meta-llama/Meta-Llama-3.1-70B-Instruct")

    # Solana
    SOLANA_RPC_URL: str = os.getenv("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")
    SOLANA_WS_URL: str = os.getenv("SOLANA_WS_URL", "wss://api.mainnet-beta.solana.com")
    HELIUS_API_KEY: str = os.getenv("HELIUS_API_KEY", "")
    HELIUS_RPC_URL: str = os.getenv("HELIUS_RPC_URL", "")

    # Payment
    DEFAULT_TOKEN: str = os.getenv("DEFAULT_TOKEN", "SOL")
    STREAM_TICK_SECONDS: int = int(os.getenv("STREAM_TICK_SECONDS", "1"))
    ESCROW_TIMEOUT_SECONDS: int = int(os.getenv("ESCROW_TIMEOUT_SECONDS", "3600"))
    MAX_PAYMENT_SOL: float = float(os.getenv("MAX_PAYMENT_SOL", "10.0"))
    MIN_PAYMENT_LAMPORTS: int = int(os.getenv("MIN_PAYMENT_LAMPORTS", "1000"))

    # Flask
    DEBUG: bool = os.getenv("FLASK_DEBUG", "true").lower() == "true"
    PORT: int = int(os.getenv("FLASK_PORT", "5001"))

    # Agent registry
    MAX_AGENTS: int = int(os.getenv("MAX_AGENTS", "100"))
    AGENT_KEYPAIR_DIR: str = os.getenv("AGENT_KEYPAIR_DIR", "./keypairs")

    # Supported SPL tokens
    SUPPORTED_TOKENS: dict[str, str] = {
        "SOL": "native",
        "USDC": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
        "USDT": "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB",
        "RAT":  "",  # placeholder for native token
    }

    LAMPORTS_PER_SOL: int = 1_000_000_000

    @classmethod
    def validate(cls) -> None:
        if not cls.LLM_API_KEY:
            raise ValueError("LLM_API_KEY is required. Copy .env.example to .env")
        if not cls.SOLANA_RPC_URL:
            raise ValueError("SOLANA_RPC_URL is required")
