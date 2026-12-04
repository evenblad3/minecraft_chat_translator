import re
import sys
import threading
import time
from deep_translator import GoogleTranslator, MyMemoryTranslator
from langdetect import DetectorFactory, detect
import minescript

DetectorFactory.seed = 0

TARGET_LANG = sys.argv[1].lower() if len(sys.argv) > 1 else "en"
FALLBACK_SOURCE = sys.argv[2].lower() if len(sys.argv) > 2 else "es"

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

ENGLISH_SLANG = {
    "hi",
    "hey",
    "hello",
    "yo",
    "sup",
    "gg",
    "wp",
    "ty",
    "thx",
    "thanks",
    "np",
    "ok",
    "okay",
    "yes",
    "no",
    "nah",
    "yeah",
    "yep",
    "lol",
    "lmao",
    "bro",
    "bruh",
    "pls",
    "plz",
    "tp",
    "tpa",
    "afk",
    "brb",
    "gtg",
    "lag",
    "help",
    "come",
    "here",
    "where",
    "what",
    "why",
    "who",
    "sell",
    "buy",
    "trade",
}

rate_lock = threading.Lock()
last_request_time = 0.0
cache = {}


def is_already_target_lang(text):
  # skip gamer slangs
  if TARGET_LANG == "en":
    words = set(re.findall(r"[a-zA-Z]+", text.lower()))
    if words and words.issubset(ENGLISH_SLANG):
      return True


  try:
    detected = detect(text)
    if detected == TARGET_LANG:
      return True
  except Exception:
    return True

  return False


def parse_chat(msg):
  clean = re.sub(r"§[0-9a-fk-or]", "", msg).strip()

  if clean.startswith("<") and ">" in clean:
    return clean[1 : clean.index(">")], clean[clean.index(">") + 1 :].strip()

  if " whispers to you: " in clean:
    return clean.split(" whispers to you: ", 1)

  if ": " in clean:
    left, text = clean.split(": ", 1)
    sender = left.split()[-1]
    return sender, text.strip()

  return None, None


def translate_text(text):
  key = (TARGET_LANG, text.lower())
  if key in cache:
    return cache[key]

  try:
    result = GoogleTranslator(source="auto", target=TARGET_LANG).translate(text)
  except Exception:
    mm_src = MYMEMORY_LOCALES.get(FALLBACK_SOURCE, FALLBACK_SOURCE)
    mm_tgt = MYMEMORY_LOCALES.get(TARGET_LANG, TARGET_LANG)
    result = MyMemoryTranslator(source=mm_src, target=mm_tgt).translate(text)

  if result:
    cache[key] = result
  return result


def translate_and_show(sender, text):
  global last_request_time
  if len(text) <= 2:
    return

  if is_already_target_lang(text):
    return

  with rate_lock:
    elapsed = time.time() - last_request_time
    if elapsed < 0.6:
      time.sleep(0.6 - elapsed)
    last_request_time = time.time()

    try:
      translated = translate_text(text)
      if translated and translated.strip().lower() != text.strip().lower():
        minescript.echo(
            f"§a[{TARGET_LANG.upper()}] §e{sender}: §f{translated}"
        )
    except Exception:
      pass


my_name = (minescript.player_name() or "").strip().lower()
recent_messages = {}

with minescript.EventQueue() as event_queue:
  event_queue.register_chat_listener()
  minescript.echo(
      f"§b[Translator] Active for '{my_name}'! Translating others to"
      f" '{TARGET_LANG}'..."
  )

  while True:
    event = event_queue.get()
    if event.type == minescript.EventType.CHAT:
      msg = event.message

      # Ignore our own script outputs
      if f"[{TARGET_LANG.upper()}]" in msg or "[Translator" in msg:
        continue

      sender, text = parse_chat(msg)
      if sender and text:
        clean_sender = sender.strip().lower()

        # skip if i was sending
        if my_name and (clean_sender == my_name or my_name in clean_sender):
          continue

        # skip whispers
        if clean_sender == "you":
          continue

        now = time.time()
        msg_key = (clean_sender, text)
        if (
            msg_key in recent_messages
            and (now - recent_messages[msg_key]) < 2.0
        ):
          continue
        recent_messages[msg_key] = now

        threading.Thread(target=translate_and_show, args=(sender, text), daemon=True).start()