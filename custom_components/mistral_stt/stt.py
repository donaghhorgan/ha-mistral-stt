"""Mistral Speech-to-Text implementation."""

import logging
from collections.abc import AsyncIterable

import aiohttp
from homeassistant.components.stt import (
    AudioBitRates,
    AudioChannels,
    AudioCodecs,
    AudioFormats,
    AudioSampleRates,
    SpeechMetadata,
    SpeechResult,
    SpeechResultState,
    SpeechToTextEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    API_TRANSCRIPTION_ENDPOINT,
    CONF_API_KEY,
    CONF_MODEL,
    DEFAULT_MODEL,
    DEFAULT_TIMEOUT,
    DOMAIN,
    INTEGRATION_NAME,
    SUPPORTED_LANGUAGES,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Mistral STT platform."""
    api_key = config_entry.data[CONF_API_KEY]
    async_add_entities([MistralSpeechToTextEntity(hass, config_entry, api_key)])


class MistralSpeechToTextEntity(SpeechToTextEntity):
    """Mistral Speech-to-Text entity."""

    def __init__(
        self, hass: HomeAssistant, config_entry: ConfigEntry, api_key: str
    ) -> None:
        """Initialize the Mistral STT entity."""
        self.hass = hass
        self._config_entry = config_entry
        self._api_key = api_key
        self._attr_name = INTEGRATION_NAME
        self._attr_unique_id = f"{DOMAIN}_{config_entry.entry_id}"

    @property
    def model(self) -> str:
        """Return the configured model."""
        # Check options first, then config data, then default
        return (
            self._config_entry.options.get(CONF_MODEL)
            or self._config_entry.data.get(CONF_MODEL)
            or DEFAULT_MODEL
        )

    @property
    def supported_languages(self) -> list[str]:
        """Return a list of supported languages."""
        return SUPPORTED_LANGUAGES

    @property
    def supported_formats(self) -> list[AudioFormats]:
        """Return a list of supported formats."""
        return [AudioFormats.WAV, AudioFormats.OGG]

    @property
    def supported_codecs(self) -> list[AudioCodecs]:
        """Return a list of supported codecs."""
        return [AudioCodecs.PCM, AudioCodecs.OPUS]

    @property
    def supported_bit_rates(self) -> list[AudioBitRates]:
        """Return a list of supported bit rates."""
        return [AudioBitRates.BITRATE_16, AudioBitRates.BITRATE_24]

    @property
    def supported_sample_rates(self) -> list[AudioSampleRates]:
        """Return a list of supported sample rates."""
        return [
            AudioSampleRates.SAMPLERATE_16000,
            AudioSampleRates.SAMPLERATE_22000,
            AudioSampleRates.SAMPLERATE_44100,
            AudioSampleRates.SAMPLERATE_48000,
        ]

    @property
    def supported_channels(self) -> list[AudioChannels]:
        """Return a list of supported channels."""
        return [AudioChannels.CHANNEL_MONO, AudioChannels.CHANNEL_STEREO]

    async def async_process_audio_stream(
        self, metadata: SpeechMetadata, stream: AsyncIterable[bytes]
    ) -> SpeechResult:
        """Process audio stream and return transcription."""
        try:
            # Read all audio data from the stream
            audio_data = b""
            async for chunk in stream:
                audio_data += chunk

            if not audio_data:
                return SpeechResult(
                    text="",
                    result=SpeechResultState.ERROR,
                )

            # Prepare the multipart form data
            data = aiohttp.FormData()
            data.add_field("model", self.model)
            data.add_field(
                "file", audio_data, filename="audio.wav", content_type="audio/wav"
            )
            if metadata.language:
                data.add_field("language", metadata.language)

            headers = {"Authorization": f"Bearer {self._api_key}"}
            timeout = aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT)

            async with (
                aiohttp.ClientSession() as session,
                session.post(
                    API_TRANSCRIPTION_ENDPOINT,
                    headers=headers,
                    data=data,
                    timeout=timeout,
                ) as response,
            ):
                if response.status == 200:
                    result = await response.json()
                    text = result.get("text", "")
                    return SpeechResult(
                        text=text,
                        result=SpeechResultState.SUCCESS,
                    )
                else:
                    error_text = await response.text()
                    _LOGGER.error(
                        "Mistral STT API error: %s - %s",
                        response.status,
                        error_text,
                    )
                    return SpeechResult(
                        text="",
                        result=SpeechResultState.ERROR,
                    )

        except TimeoutError:
            _LOGGER.error("Mistral STT API timeout")
            return SpeechResult(
                text="",
                result=SpeechResultState.ERROR,
            )
        except Exception as e:
            _LOGGER.error("Mistral STT API error: %s", e)
            return SpeechResult(
                text="",
                result=SpeechResultState.ERROR,
            )
