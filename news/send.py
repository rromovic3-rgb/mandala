"""Отправляет текст в Телеграм от бота @mandala_goal_bot.

Как запускать:
    python3 news/send.py "Привет!"          # текст прямо в команде
    python3 news/send.py --file digest.md   # текст из файла

Токен берётся из файла .env (TELEGRAM_BOT_TOKEN) и никогда не печатается.
Кому отправлять, берётся из TELEGRAM_CHAT_ID в .env, иначе из CHAT_ID ниже.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

CHAT_ID = "6874584347"  # твой чат с ботом
LIMIT = 4000            # Телеграм принимает до 4096 символов в одном сообщении
HERE = os.path.dirname(os.path.abspath(__file__))
ENV = os.path.join(HERE, "..", ".env")


def read_env(path):
    values = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip()
    return values


def split(text):
    """Режет длинный текст на куски по абзацам, чтобы влезть в лимит."""
    parts, current = [], ""
    for block in text.split("\n\n"):
        if current and len(current) + len(block) + 2 > LIMIT:
            parts.append(current)
            current = ""
        current = (current + "\n\n" + block) if current else block
        while len(current) > LIMIT:
            parts.append(current[:LIMIT])
            current = current[LIMIT:]
    if current:
        parts.append(current)
    return parts


def send(token, chat_id, text):
    data = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": text,
        "disable_web_page_preview": "true",
    }).encode()
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        with urllib.request.urlopen(url, data=data, timeout=30) as r:
            return json.load(r).get("ok", False)
    except urllib.error.HTTPError as e:
        print("Телеграм ответил ошибкой:", e.code, e.read().decode()[:300])
        return False


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)
    if args[0] == "--file":
        with open(args[1], encoding="utf-8") as f:
            text = f.read().strip()
    else:
        text = " ".join(args)
    env = read_env(ENV)
    token = env.get("TELEGRAM_BOT_TOKEN")
    if not token:
        print("В .env нет TELEGRAM_BOT_TOKEN")
        sys.exit(1)
    chat_id = env.get("TELEGRAM_CHAT_ID", CHAT_ID)
    parts = split(text)
    ok = all(send(token, chat_id, p) for p in parts)
    print("Отправлено" if ok else "Не отправлено", f"({len(parts)} сообщ.)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
