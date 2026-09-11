"""Keep automated tests deterministic and offline even when a developer has a .env model configured."""
import os

os.environ["LLM_PROVIDER"] = "mock"
os.environ.pop("OPENAI_API_KEY", None)
