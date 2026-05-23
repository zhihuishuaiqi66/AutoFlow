from __future__ import annotations
import json
from pathlib import Path
from datetime import datetime

class Memory:
    def __init__(self, path: str = "./memory"):
        self.path = Path(path)
        self.path.mkdir(parents=True, exist_ok=True)
        self.current_file = self.path / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"

    def save(self, key: str, value: dict):
        entry = {"key": key, "value": value, "timestamp": datetime.now().isoformat()}
        with open(self.current_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def get(self, key: str) -> dict | None:
        for file in sorted(self.path.glob("*.jsonl"), reverse=True):
            with open(file, "r", encoding="utf-8") as f:
                for line in f:
                    entry = json.loads(line)
                    if entry["key"] == key:
                        return entry["value"]
        return None

    def list_keys(self) -> list[str]:
        keys = set()
        for file in self.path.glob("*.jsonl"):
            with open(file, "r", encoding="utf-8") as f:
                for line in f:
                    entry = json.loads(line)
                    keys.add(entry["key"])
        return list(keys)
