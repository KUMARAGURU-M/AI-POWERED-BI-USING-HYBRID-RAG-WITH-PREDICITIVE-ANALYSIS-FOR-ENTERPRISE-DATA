import hashlib
import json
import os

CACHE_DIR = "cache"
os.makedirs(CACHE_DIR, exist_ok=True)


def _hash_prompt(prompt: str) -> str:
    return hashlib.md5(prompt.encode()).hexdigest()


def get_cached_response(prompt: str):
    key = _hash_prompt(prompt)
    path = os.path.join(CACHE_DIR, f"{key}.json")

    if os.path.exists(path):
        print("🟢 CACHE HIT")
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    print("🔴 CACHE MISS")
    return None


def set_cached_response(prompt: str, response: dict):
    key = _hash_prompt(prompt)
    path = os.path.join(CACHE_DIR, f"{key}.json")

    with open(path, "w", encoding="utf-8") as f:
        json.dump(response, f, indent=2)
