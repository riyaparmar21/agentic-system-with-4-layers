# run_logger.py
import os
import json
from datetime import datetime, timezone
from typing import Any, Dict

LOG_DIR = "logs"
RUNS_FILE = os.path.join(LOG_DIR, "run_logs.jsonl")

class RunLogger:
    def __init__(self, log_dir: str = LOG_DIR):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)

    def _timestamp(self) -> str:
        return datetime.now(timezone.utc).isoformat().replace(":", "-")

    def log_run(self, run_data: Dict[str, Any]) -> str:
        """
        Appends a compact JSON-line summary to run_logs.jsonl and writes
        a pretty-printed full JSON to logs/latest_run_<timestamp>.json.
        Returns path to the pretty JSON file.
        """
        ts = self._timestamp()
        # Minimal envelope for line
        line_envelope = {
            "timestamp": ts,
            "title": run_data.get("title") or run_data.get("goal") or "run",
            "task_id": run_data.get("final_plan", {}).get("task_id"),
            "summary": run_data.get("summary", None)
        }

        # Append to jsonl (one-line per run)
        with open(RUNS_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(line_envelope, ensure_ascii=False) + "\n")

        # Save pretty full run file
        pretty_path = os.path.join(self.log_dir, f"latest_run_{ts}.json")
        with open(pretty_path, "w", encoding="utf-8") as f:
            json.dump(run_data, f, indent=2, ensure_ascii=False)

        return pretty_path
