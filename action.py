# action.py
from models import ActionInput, FinalPlan, TaskStep
from uuid import uuid4
from datetime import datetime
import math

def generate_task_steps(decision, perception):
    # Decompose into steps via simple heuristics
    title = perception.inferred_goal[:80]
    total_hours = decision.estimated_total_hours
    # split into 4 steps by default, weighted
    num_steps = 4
    step_hours = round(max(1.0, total_hours / num_steps), 1)
    steps = []
    for i in range(num_steps):
        sid = f"step-{i+1}"
        t = f"Step {i+1}: {decision.milestones[i] if i < len(decision.milestones) else 'Work'}"
        desc = f"Work on {decision.milestones[i] if i < len(decision.milestones) else 'task detail'}; focus on key deliverables."
        depends = [f"step-{i}"] if i > 0 else []
        steps.append(TaskStep(id=sid, title=t, description=desc, estimated_hours=step_hours, depends_on=depends))
    return title, steps

def act(inp: ActionInput) -> FinalPlan:
    dec = inp.decision
    per = inp.perception
    task_id = str(uuid4())
    title, steps = generate_task_steps(dec, per)
    total = sum(s.estimated_hours for s in steps)
    # verification checks
    checks = [
        "Do a quick smoke test for the first deliverable.",
        "Verify milestone acceptance criteria with the user.",
        "Run at least one end-to-end check."
    ]
    plan = FinalPlan(
        task_id=task_id,
        title=title,
        steps=steps,
        milestones=dec.milestones,
        total_estimated_hours=round(total, 1),
        verification_checks=checks
    )
    return plan
