# Mistral STT for Home Assistant

## ⚠️ No longer maintained — superseded by ha-mistral-ai

This repository is no longer maintained. It has been superseded by
[**ha-mistral-ai**](https://github.com/donaghhorgan/ha-mistral-ai), which
provides speech-to-text alongside a conversation agent, AI tasks and
text-to-speech — all from a single config entry and a single API key.

**Migrating is a fresh install, not an upgrade.** The two integrations use
different Home Assistant domains (`mistral_stt` here, `mistral_ai` there), so
your existing config entry will not carry over. To move across:

1. Remove the **Mistral Speech-to-Text** integration under Settings → Devices &
   Services, then uninstall it from HACS.
2. In HACS, add `https://github.com/donaghhorgan/ha-mistral-ai` as a custom
   repository with the category **Integration**, and install it.
3. Restart Home Assistant, then add the **Mistral AI** integration and enter
   your API key from the [Mistral Platform](https://console.mistral.ai/).
4. Under Settings → Voice assistants, point your assistant's speech-to-text at
   the new entity.

The rest of this README is kept for reference only.

---

A Home Assistant custom component that integrates with
[Mistral AI's Voxtral](https://mistral.ai/news/pixtral-large/) for
high-quality speech-to-text transcription.

## Features

- High-quality speech transcription using Mistral's Voxtral models
- Multiple languages support
- Audio formats: WAV, OGG, FLAC, MP3
- Semantic understanding capabilities
- Home Assistant Assist pipeline integration
- Configurable language and model settings

## Installation

### Option 1: HACS (Recommended)

1. Ensure that [HACS](https://hacs.xyz/) is installed
2. In the HACS panel, go to Integrations
3. Click the three dots menu and select Custom repositories
4. Add this repository URL: `https://github.com/donaghhorgan/ha-mistral-stt`
5. Select Integration as the category and click ADD
6. Find "Mistral STT" in the integration list and click Download
7. Restart Home Assistant
8. Go to Settings → Devices & Services → Add Integration
9. Search for "Mistral STT" and enter your API key from [Mistral Platform](https://console.mistral.ai/)

### Option 2: Manual Installation

1. Download the latest release from the [releases page](https://github.com/donaghhorgan/ha-mistral-stt/releases)
2. Extract the contents to your `custom_components/mistral_stt` directory
3. Restart Home Assistant
4. Go to Settings → Devices & Services → Add Integration
5. Search for "Mistral STT" and enter your API key from [Mistral Platform](https://console.mistral.ai/)

## Usage

Configure the STT provider in Home Assistant Assist:

1. Go to Settings → Voice assistants
2. Select your assistant configuration
3. Set Speech-to-text to "Mistral STT"
4. Save the configuration

Use in automations for voice command processing:

```yaml
automation:
  - alias: "Process voice commands"
    trigger:
      platform: event
      event_type: speech_to_text_result
    action:
      - service: notify.persistent_notification
        data:
          message: "Transcribed: {{ trigger.event.data.text }}"
```

## Configuration Options

The integration supports various audio formats (WAV, OGG, FLAC, MP3) and
multiple languages. Language detection is automatic, but you can configure:

• **Language**: Auto-detect or specify target language
• **Model**: Choose between available Mistral Voxtral models
• **Timeout**: Configure request timeout settings

Advanced parameters like audio quality optimization and response format can
be configured during setup.

## Troubleshooting

• Invalid API Key: Verify your API key from the [Mistral Platform](https://console.mistral.ai/)
• Connection Issues: Ensure Home Assistant can reach `api.mistral.ai`
• Rate Limiting: Check your usage limits on the Mistral Platform

Enable debug logging by adding this to `configuration.yaml`:

```yaml
logger:
  logs:
    custom_components.mistral_stt: debug
```

## Development & Contributing

This project includes several development tools and linting checks to ensure
code quality and consistency.

### Setup

```bash
git clone https://github.com/donaghhorgan/ha-mistral-stt.git
cd ha-mistral-stt
uv sync --dev
uv run pre-commit install
```

The project uses pre-commit hooks for code quality, including formatting
(ruff), linting (mypy), and security scanning (bandit).

## Support

• Integration Issues: [GitHub Issues](https://github.com/donaghhorgan/ha-mistral-stt/issues)
• API Issues: [Mistral Support](https://mistral.ai/support)

## License

GPLv3 License
