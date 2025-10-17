# decision.py
from models import DecisionInput, DecisionOutput
from datetime import datetime
import math

def decide(dec_in: DecisionInput) -> DecisionOutput:
    p = dec_in.perception
    # Decide strategy using simple heuristic
    keywords = set(p.keywords)
    if "website" in keywords or "app" in keywords:
        strategy = "iterative"  # prefer iterative (MVP -> expand)
    elif "study" in keywords or "test" in keywords:
        strategy = "agile"  # iterative sprints
    else:
        strategy = "waterfall" if "deadline" in p.constraints else "iterative"

    # Estimate hours using heuristic: length of description * factor, adjusted by user's availability
    base_hours = max(4.0, len(p.inferred_goal.split()) * 1.5)
    # If deadline constrained, increase estimate buffer
    buffer = 1.2 if "deadline" in p.constraints else 1.0
    estimated_total_hours = round(base_hours * buffer, 1)

    # Build simple milestones
    milestones = []
    if strategy == "iterative":
        milestones = ["MVP / Minimum Viable Deliverable", "Test & Feedback", "Polish & finalize"]
    elif strategy == "agile":
        milestones = ["Sprint 1: Foundation", "Sprint 2: Growth", "Sprint 3: Finalize"]
    else:
        milestones = ["Design", "Implementation", "Testing", "Delivery"]

    # Clarification rule
    require_clarification = False
    clarification_questions = []
    if p.confidence < 0.7:
        require_clarification = True
        clarification_questions.append("Can you provide more specifics or a short example of success for this goal?")
    if estimated_total_hours > 80:
        # ask about team or budget
        clarification_questions.append("Do you have a team or is this a solo project?")

    return DecisionOutput(
        strategy=strategy,
        require_clarification=require_clarification,
        clarification_questions=clarification_questions,
        estimated_total_hours=estimated_total_hours,
        milestones=milestones
    )
