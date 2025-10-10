"""Mistral Speech-to-Text implementation."""

import logging
import time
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
    _LOGGER.debug(
        "Setting up Mistral STT platform for entry: %s", config_entry.entry_id
    )
    api_key = config_entry.data[CONF_API_KEY]
    entity = MistralSpeechToTextEntity(hass, config_entry, api_key)
    _LOGGER.debug("Created Mistral STT entity with model: %s", entity.model)
    async_add_entities([entity])


class MistralSpeechToTextEntity(SpeechToTextEntity):
    """Mistral Speech-to-Text entity."""

    def __init__(
        self, hass: HomeAssistant, config_entry: ConfigEntry, api_key: str
    ) -> None:
        """Initialize the Mistral STT entity."""
        _LOGGER.debug(
            "Initializing Mistral STT entity for entry: %s", config_entry.entry_id
        )
        self.hass = hass
        self._config_entry = config_entry
        self._api_key = api_key
        self._attr_name = INTEGRATION_NAME
        self._attr_unique_id = f"{DOMAIN}_{config_entry.entry_id}"
        _LOGGER.debug(
            "Mistral STT entity initialized with unique_id: %s", self._attr_unique_id
        )

    @property
    def model(self) -> str:
        """Return the configured model."""
        # Check options first, then config data, then default
        model = (
            self._config_entry.options.get(CONF_MODEL)
            or self._config_entry.data.get(CONF_MODEL)
            or DEFAULT_MODEL
        )
        _LOGGER.debug("Using model: %s", model)
        return model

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
        start_time = time.time()
        _LOGGER.debug("Starting audio stream processing with metadata: %s", metadata)

        try:
            # Read all audio data from the stream
            audio_read_start = time.time()
            audio_data = b""
            chunk_count = 0
            async for chunk in stream:
                audio_data += chunk
                chunk_count += 1

            audio_read_time = time.time() - audio_read_start
            audio_size = len(audio_data)
            _LOGGER.debug(
                "Received %d audio chunks, total size: %d bytes in %.3f seconds",
                chunk_count,
                audio_size,
                audio_read_time,
            )

            if not audio_data:
                total_time = time.time() - start_time
                _LOGGER.warning(
                    "No audio data received from stream after %.3f seconds", total_time
                )
                return SpeechResult(
                    text="",
                    result=SpeechResultState.ERROR,
                )

            # Prepare the multipart form data
            _LOGGER.debug(
                "Preparing API request with model: %s, language: %s",
                self.model,
                metadata.language,
            )
            data = aiohttp.FormData()
            data.add_field("model", self.model)
            data.add_field(
                "file", audio_data, filename="audio.wav", content_type="audio/wav"
            )
            if metadata.language:
                data.add_field("language", metadata.language)

            headers = {
                "Authorization": f"Bearer {self._api_key[:10]}..."
            }  # Don't log full API key
            timeout = aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT)

            api_request_start = time.time()
            _LOGGER.debug(
                "Making API request to Mistral STT endpoint with timeout: %ds",
                DEFAULT_TIMEOUT,
            )

            async with (
                aiohttp.ClientSession() as session,
                session.post(
                    API_TRANSCRIPTION_ENDPOINT,
                    headers=headers,
                    data=data,
                    timeout=timeout,
                ) as response,
            ):
                api_request_time = time.time() - api_request_start
                _LOGGER.debug(
                    "Received API response with status: %d in %.3f seconds",
                    response.status,
                    api_request_time,
                )

                if response.status == 200:
                    result = await response.json()
                    text = result.get("text", "")
                    total_time = time.time() - start_time
                    _LOGGER.debug(
                        "Transcription successful. Text length: %d characters",
                        len(text),
                    )
                    _LOGGER.debug(
                        "Transcribed text: %s",
                        text[:100] + "..." if len(text) > 100 else text,
                    )
                    _LOGGER.debug(
                        "Total STT processing time: %.3f seconds (audio read: %.3f, API: %.3f)",
                        total_time,
                        audio_read_time,
                        api_request_time,
                    )
                    return SpeechResult(
                        text=text,
                        result=SpeechResultState.SUCCESS,
                    )
                else:
                    error_text = await response.text()
                    total_time = time.time() - start_time
                    _LOGGER.error(
                        "Mistral STT API error: %s - %s",
                        response.status,
                        error_text,
                    )
                    _LOGGER.debug("Full API error response: %s", error_text)
                    _LOGGER.debug(
                        "STT processing failed after %.3f seconds (audio read: %.3f, API: %.3f)",
                        total_time,
                        audio_read_time,
                        api_request_time,
                    )
                    return SpeechResult(
                        text="",
                        result=SpeechResultState.ERROR,
                    )

        except TimeoutError:
            total_time = time.time() - start_time
            _LOGGER.error(
                "Mistral STT API timeout after %ds (total processing time: %.3f seconds)",
                DEFAULT_TIMEOUT,
                total_time,
            )
            return SpeechResult(
                text="",
                result=SpeechResultState.ERROR,
            )
        except Exception as e:
            total_time = time.time() - start_time
            _LOGGER.error("Mistral STT API error: %s", e)
            _LOGGER.debug("Full exception details", exc_info=True)
            _LOGGER.debug("STT processing failed after %.3f seconds", total_time)
            return SpeechResult(
                text="",
                result=SpeechResultState.ERROR,
            )
