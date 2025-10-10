# Mistral Speech-to-Text for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/custom-components/hacs)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A Home Assistant custom integration that provides speech-to-text functionality
using Mistral AI's Voxtral audio transcription models.

## Features

- 🎙️ Real-time speech-to-text transcription
- 🌍 Support for multiple languages
- 📁 Multiple audio formats (WAV, OGG, FLAC)
- 🔄 Async processing for optimal performance
- ⚙️ Easy configuration through Home Assistant UI
- 🏠 Compatible with Home Assistant Assist pipeline
- 🔐 Secure API key management
- 🧠 Powered by Mistral's Voxtral models with semantic understanding

## Prerequisites

- Home Assistant 2023.9.0 or later
- Mistral AI API key ([Get one here](https://console.mistral.ai/))

## Installation

### Via HACS (Recommended)

1. **Add this repository to HACS:**
   - Open HACS in your Home Assistant
   - Click on "Integrations"
   - Click the three dots in the top right corner
   - Select "Custom repositories"
   - Add `https://github.com/donaghhorgan/ha-mistral-stt` as repository
   - Select "Integration" as category
   - Click "Add"

2. **Install the integration:**
   - Search for "Mistral Speech-to-Text" in HACS
   - Click "Download"
   - Restart Home Assistant

### Manual Installation

1. Download the latest release from GitHub
2. Extract the `custom_components/mistral_stt` folder to your
   `custom_components` directory
3. Restart Home Assistant

## Configuration

### Step 1: Get Mistral AI API Key

1. Visit [Mistral AI Console](https://console.mistral.ai/)
2. Sign up or log in to your account
3. Navigate to API keys section
4. Create a new API key
5. Copy the API key (you'll need it for configuration)

### Step 2: Add Integration

1. In Home Assistant, go to **Settings** > **Devices & Services**
2. Click **"+ Add Integration"**
3. Search for **"Mistral Speech-to-Text"**
4. Enter your Mistral AI API key when prompted
5. Click **"Submit"**

## Usage

### With Home Assistant Assist

1. Go to **Settings** > **Voice assistants**
2. Select your preferred assistant
3. In the **Speech-to-text** dropdown, select **"Mistral Speech-to-Text"**
4. Save the configuration

### In Automations

You can use the speech-to-text service in automations:

```yaml
automation:
  - alias: "Voice Command Processing"
    trigger:
      platform: event
      event_type: speech_to_text_result
    action:
      - service: notify.persistent_notification
        data:
          message: "Transcribed: {{ trigger.event.data.text }}"
```

### Supported Languages

The integration supports transcription in multiple languages, including:

- English (en)
- Spanish (es)
- French (fr)
- German (de)
- Italian (it)
- Portuguese (pt)
- Russian (ru)
- Chinese (zh)
- Japanese (ja)
- Korean (ko)
- And many more...

**Note:** Mistral AI has not published an official comprehensive list of
supported languages for Voxtral models. Language support should be verified
through testing for your specific use case.

### Supported Audio Formats

- **Formats:** WAV, OGG, FLAC
- **Codecs:** PCM, OPUS, FLAC
- **Sample Rates:** 16kHz, 44.1kHz
- **Channels:** Mono, Stereo
- **Bit Rate:** 16-bit

## API Information

This integration uses the Mistral AI Audio Transcription API:

- **Endpoint:** `https://api.mistral.ai/v1/audio/transcriptions`
- **Documentation:** [Mistral AI Audio API](https://docs.mistral.ai/capabilities/audio/)
- **Authentication:** Bearer token (API key)

## Troubleshooting

### Common Issues

1. **"Invalid API key" error:**
   - Verify your API key is correct
   - Ensure the API key has proper permissions
   - Check if your Mistral AI account is active

2. **"Cannot connect" error:**
   - Check your internet connection
   - Verify Home Assistant can reach external APIs
   - Check firewall settings

3. **Transcription not working:**
   - Ensure audio format is supported
   - Check audio quality and volume levels
   - Verify the selected language is correct

### Debug Logging

To enable debug logging, add the following to your `configuration.yaml`:

```yaml
logger:
  default: warning
  logs:
    custom_components.mistral_stt: debug
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE)
file for details.

## Support

If you find this integration useful, please consider:

- ⭐ Starring this repository
- 🐛 Reporting issues
- 💡 Suggesting new features
- 🔄 Contributing code

## Disclaimer

This integration is not officially affiliated with Mistral AI. Use of the
Mistral AI API is subject to their terms of service and pricing.
