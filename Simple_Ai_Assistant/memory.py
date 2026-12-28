
import os
import json
from datetime import datetime
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

_chat_folder = os.getenv("CHAT_FOLDER") or "chat_history"
CHAT_FOLDER = _chat_folder if os.path.isabs(_chat_folder) else os.path.join(BASE_DIR, _chat_folder)


def save_file(path, messages):

    if path is None:
        filename = datetime.now().strftime("%y-%m-%d_%H-%M-%S")
        path = os.path.join(CHAT_FOLDER, f"{filename}.json")

    os.makedirs(CHAT_FOLDER, exist_ok=True)

    data = {
        "title": messages[0]["content"][:30],
        "updated": datetime.now().strftime("%y-%m-%d_%H-%M-%S"),
        "messages": messages
    }

    tmp_path = path + ".tmp"

    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    os.replace(tmp_path, path)

    return path


def load_data(path):

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data


def list_chat():

    if not os.path.exists(CHAT_FOLDER):
        return []

    chats = []

    for chat_file_name in os.listdir(CHAT_FOLDER):

        if not chat_file_name.endswith(".json"):
            continue

        path = os.path.join(CHAT_FOLDER, chat_file_name)

        try:
            data = load_data(path)
        except (json.JSONDecodeError, OSError):
            print(f"Skipped unreadable chat file: {chat_file_name}")
            continue

        chats.append({
            "path": path,
            "title": data.get("title"),
            "updated": data.get("updated"),
            "count": len(data["messages"]),
        })

    chats.sort(
        key=lambda chat: chat["updated"] or "",
        reverse=True
    )

    return chats
