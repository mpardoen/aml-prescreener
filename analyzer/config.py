"""Settings for the AML analyzer prototype."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATASET = os.environ.get("DATASET", os.path.join(ROOT, "data", "synthetic", "v1.3"))
DATAGEN = os.path.join(ROOT, "datagen")
RUNS = os.environ.get("RUNS", os.path.join(HERE, "runs"))

# A small model on purpose: its output should resemble what a locally run model would give
# (the answering model must eventually run locally, docs/history.md 2026-10-18).
MODEL = "claude-haiku-5-5"
EFFORT = "medium"
MAX_TOKENS = 16000

# The legal index built by legal/index.py (LanceDB, local, not in git), and the Ollama
# embedding model it was built with.
LEGAL_INDEX = os.environ.get("LEGAL_INDEX", os.path.join(ROOT, "legal", "data", "lancedb"))
OLLAMA_EMBED = os.environ.get("OLLAMA_EMBED", "http://127.0.0.1:11434/api/embed")  # "localhost" tries IPv6 first on Windows
EMBED_MODEL = "qwen3-embedding:4b"
LAW_PER_QUERY = 5  # binding texts and guidance per legal question
MATERIAL_PER_QUERY = 3  # decisions and preparatory works per legal question
SOURCE_TEXT = "summary"  # "summary" (analyzer/legal_summaries.jsonl, made by summarize.py) or "excerpt"
EXCERPT_CHARS = 1400  # text shown per provision when SOURCE_TEXT is "excerpt"

# API key: Windows Credential Manager (or the OS keyring elsewhere), set once outside Claude Code with
#   .venv/Scripts/python -m keyring set aml-prescreener anthropic
# falling back to ANTHROPIC_API_KEY. Kept out of files and of the global environment, where
# Claude Code itself would pick it up.
KEYRING_SERVICE, KEYRING_USER = "aml-prescreener", "anthropic"


def client():
    import anthropic
    key = None
    try:
        import keyring
        key = keyring.get_password(KEYRING_SERVICE, KEYRING_USER)
    except Exception:  # no keyring package or backend
        pass
    return anthropic.Anthropic(api_key=key) if key else anthropic.Anthropic()
