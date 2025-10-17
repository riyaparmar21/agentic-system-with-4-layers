# memory.py
from models import MemoryRecord, UserPreferences
import json
from typing import List, Optional
from datetime import datetime
import os

MEMORY_FILE = "agent_memory.json"

class MemoryStore:
    def __init__(self, filename: str = MEMORY_FILE):
        self.filename = filename
        if not os.path.exists(self.filename):
            with open(self.filename, "w") as f:
                json.dump({"preferences": {}, "tasks": []}, f)

    def load(self):
        with open(self.filename, "r") as f:
            return json.load(f)

    def save(self, data):
        with open(self.filename, "w") as f:
            json.dump(data, f, indent=2)

    def save_preferences(self, prefs: UserPreferences):
        data = self.load()
        data["preferences"] = prefs.dict()
        self.save(data)

    def get_preferences(self) -> Optional[UserPreferences]:
        data = self.load()
        if data.get("preferences"):
            return UserPreferences(**data["preferences"])
        return None

    def add_task_record(self, record: MemoryRecord):
        data = self.load()
        tasks = data.get("tasks", [])
        tasks.append(record.dict())
        data["tasks"] = tasks
        self.save(data)

    def list_tasks(self) -> List[MemoryRecord]:
        data = self.load()
        return [MemoryRecord(**t) for t in data.get("tasks", [])]
