# perception.py
from models import PerceptionInput, PerceptionOutput
import re
from typing import List
from datetime import datetime

def _extract_deadline(text: str) -> str:
    # naive detection of date words like "in 2 weeks", "by next Friday", "by 2025-10-30"
    m = re.search(r'\bin\s+(\d+)\s+(day|days|week|weeks|month|months)\b', text.lower())
    if m:
        return f"in {m.group(1)} {m.group(2)}"
    m2 = re.search(r'\bby\s+([A-Za-z0-9\-]+)\b', text.lower())
    if m2:
        return f"by {m2.group(1)}"
    return ""

def _keywords_from_text(text: str) -> List[str]:
    words = re.findall(r'\b[a-zA-Z0-9\-]{3,}\b', text.lower())
    common = {"build", "create", "prepare", "design", "website", "app", "study", "test", "plan"}
    keywords = [w for w in words if w not in {"the","and","for","with","to","a","an","of"}]
    # prioritize obvious words and common set
    prioritized = [w for w in keywords if w in common]
    return (prioritized + keywords)[:12]

def perceive(inp: PerceptionInput) -> PerceptionOutput:
    raw = inp.raw_user_goal.strip()
    deadline = _extract_deadline(raw)
    keywords = _keywords_from_text(raw)
    # constraints heuristics
    constraints = []
    if "budget" in raw.lower() or "$" in raw:
        constraints.append("budget")
    if "deadline" in raw.lower() or deadline:
        constraints.append("deadline")
    if "team" in raw.lower():
        constraints.append("collaboration/team")
    # fallback confidence
    confidence = 0.9 if len(keywords) > 0 else 0.6
    inferred_goal = raw  # simple: echo; more complex agents would normalize/intent-label
    return PerceptionOutput(
        inferred_goal=inferred_goal,
        constraints=constraints,
        keywords=keywords,
        target_deadline=deadline if deadline else None,
        confidence=confidence
    )
