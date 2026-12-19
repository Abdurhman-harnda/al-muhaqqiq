import io
import re
import time
import wave

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(http_options=types.HttpOptions(api_version="v1beta"))

TTS_MODELS = ["gemini-3.8-flash-lite-tts", "gemini-3.8-flash-tts"]
cache = {}

blocked = set()


def to_wav(pcm, rate):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)
    return buf.getvalue()


def generate(text, voice, model):
    config = types.GenerateContentConfig(
        response_modalities=["audio"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice)
            )
        ),
    )
    audio = bytearray()
    rate = 24000
    for chunk in client.models.generate_content_stream(
        model=model,
        contents=f"## Transcript:\n{text}",
        config=config,
    ):
        if (
            chunk.parts
            and chunk.parts[0].inline_data
            and chunk.parts[0].inline_data.data
        ):
            audio.extend(chunk.parts[0].inline_data.data)
            m = re.search(r"rate=(\d+)", chunk.parts[0].inline_data.mime_type or "")
            if m:
                rate = int(m.group(1))
    if not audio:
        raise ValueError("no audio returned")
    return to_wav(bytes(audio), rate)


def speech(text, voice):
    key = (text, voice)
    if key in cache:
        return cache[key]
    last_error = RuntimeError("no voice model available")
    for model in TTS_MODELS:
        if model in blocked:
            continue
        for attempt in range(2):
            try:
                wav = generate(text, voice, model)
                if len(cache) > 200:
                    cache.clear()
                cache[key] = wav
                return wav
            except Exception as error:
                last_error = error
                print(model, "failed:", str(error)[:120])
                if "429" in str(error):
                    blocked.add(model)
                    break
                time.sleep(1)
    raise last_error
