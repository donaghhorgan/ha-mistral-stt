"""Constants for the Mistral Speech-to-Text integration."""

# Integration domain
DOMAIN = "mistral_stt"

# Integration metadata
INTEGRATION_NAME = "Mistral Speech-to-Text"

# API constants
API_BASE_URL = "https://api.mistral.ai/v1"
API_TRANSCRIPTION_ENDPOINT = f"{API_BASE_URL}/audio/transcriptions"
API_MODELS_ENDPOINT = f"{API_BASE_URL}/models"

# Request configuration
DEFAULT_TIMEOUT = 30

# Configuration keys
CONF_API_KEY = "api_key"
CONF_MODEL = "model"

# Default model
DEFAULT_MODEL = "voxtral-mini-latest"

# Available models with descriptions
AVAILABLE_MODELS = {
    "voxtral-mini-latest": "Voxtral Mini Latest (recommended)",
}

# Platforms
PLATFORMS = ["stt"]

# Supported languages for Mistral Voxtral models
# Note: Mistral AI has not published an official comprehensive list of supported
# languages for their Voxtral models. This list includes commonly supported languages
# based on available examples in their documentation and testing.
# Individual language support should be verified through testing.
# Reference: https://docs.mistral.ai/capabilities/audio/
SUPPORTED_LANGUAGES = [
    "en",  # English - documented in examples
    "fr",  # French
    "es",  # Spanish
    "de",  # German
    "it",  # Italian
    "pt",  # Portuguese
    "ru",  # Russian
    "zh",  # Chinese
    "ja",  # Japanese
    "ko",  # Korean
    "ar",  # Arabic
    "hi",  # Hindi
    "nl",  # Dutch
    "sv",  # Swedish
    "da",  # Danish
    "no",  # Norwegian
    "fi",  # Finnish
    "pl",  # Polish
    "cs",  # Czech
    "hu",  # Hungarian
    "tr",  # Turkish
    "he",  # Hebrew
    "th",  # Thai
    "vi",  # Vietnamese
    "id",  # Indonesian
    "ms",  # Malay
    "uk",  # Ukrainian
    "bg",  # Bulgarian
    "hr",  # Croatian
    "sk",  # Slovak
    "sl",  # Slovenian
    "et",  # Estonian
    "lv",  # Latvian
    "lt",  # Lithuanian
    "ro",  # Romanian
    "el",  # Greek
    "ca",  # Catalan
    "eu",  # Basque
    "gl",  # Galician
    "is",  # Icelandic
    "mt",  # Maltese
    # Add more languages as they are confirmed to work with Voxtral
]
