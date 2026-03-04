"""Google TTS audio generation. Supports en / hi / kn."""
import tempfile
from gtts import gTTS

_LANG_MAP = {"en": "en", "hi": "hi", "kn": "kn"}


def text_to_audio(text: str, language: str = "en") -> str:
    """Returns path to generated .mp3 temp file."""
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tmp.close()
    gTTS(text=text, lang=_LANG_MAP.get(language, "en"), slow=False).save(tmp.name)
    return tmp.name
