"""Central config — reads .env once. Import from here; never call os.getenv elsewhere."""
import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
MODEL_NAME: str        = os.getenv("MODEL_NAME", "claude-sonnet-4-5")
MAX_TOKENS: int        = int(os.getenv("MAX_TOKENS", "8192"))

# Local embeddings — Anthropic has no embeddings API, this is correct industry practice.
# Model is ~80MB, downloaded once to ~/.cache/huggingface/hub/ and cached forever.
EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

CHUNK_SIZE: int    = 500
CHUNK_OVERLAP: int = 50
RAG_TOP_K: int     = 3
