import os
import anthropic
import dotenv

dotenv.load_dotenv()

SONNET_MODEL = "claude-sonnet-4-6"
HAIKU_MODEL = "claude-haiku-4-5"
DEFAULT_MAX_TOKENS = 16000
TIMEOUT = 120.0

client = anthropic.Anthropic(
    api_key=os.getenv('ANTHROPIC_API_KEY'),
    timeout=TIMEOUT,
)
