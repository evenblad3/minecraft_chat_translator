import sys
from deep_translator import GoogleTranslator, MyMemoryTranslator
import minescript

if len(sys.argv) < 3:
  minescript.echo("§cUsage: \\say <lang_code> <your message>")
  sys.exit()

target_lang = sys.argv[1].lower()
message = " ".join(sys.argv[2:])

MYMEMORY_LOCALES = {
    "en": "en-US",
    "ta": "ta-IN",
    "hi": "hi-IN",
    "te": "te-IN",
    "ml": "ml-IN",
    "kn": "kn-IN",
    "es": "es-ES",
    "fr": "fr-FR",
    "de": "de-DE",
    "ru": "ru-RU",
    "ja": "ja-JP",
    "ko": "ko-KR",
    "ar": "ar-SA",
    "pt": "pt-PT",
    "zh": "zh-CN",
}

translated = None

try:
  translated = GoogleTranslator(source="auto", target=target_lang).translate(
      message
  )
except Exception:
  try:
    mm_target = MYMEMORY_LOCALES.get(target_lang, target_lang)
    translated = MyMemoryTranslator(
        source="en-US", target=mm_target
    ).translate(message)
  except Exception:
    minescript.echo(
        f"§c[Translate Error] Could not translate to '{target_lang}' right now."
    )

if translated:
  minescript.chat(translated)
