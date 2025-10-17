# main.py (REPLACE your current main.py with this)
from models import (
    UserPreferences, PerceptionInput, DecisionInput, ActionInput, MemoryRecord
)
from perception import perceive
from decision import decide
from action import act
from memory import MemoryStore
from prompt_qualifier import validate, refine
from readme_generator import generate_readme
from datetime import datetime, timezone
import json
import uuid
import os
from run_logger import RunLogger


SYSTEM_PROMPT_TEMPLATE = """
SYSTEM PROMPT:
You are a Task Breakdown Assistant. Follow strict structured, step-by-step reasoning.
1) EXPLICIT REASONING: Always reason step-by-step and label each step (Step 1, Step 2...).
2) STRUCTURED OUTPUT: Final output MUST be a JSON object matching the schema: title, task_id, steps[], milestones[], total_estimated_hours, verification_checks.
3) SEPARATION: Mark reasoning sections as "REASONING" and execution sections as "TOOL/ACTION".
4) CONVERSATION LOOP: If lacking information, produce a 'clarify' response with explicit questions, then wait for user input.
5) INSTRUCTIONAL FRAMING: Provide examples for outputs when relevant.
6) SELF-CHECKS: After producing a plan, include 2 sanity checks explaining why plan is valid.
7) REASONING TYPE: Tag reasoning types used (e.g., heuristics, estimation, decomposition).
8) FALLBACKS: If uncertain, return 'require_clarification': true and list questions.
Embed user preferences below:
{preferences_block}
End of system prompt.
"""

def build_system_prompt(preferences: UserPreferences) -> str:
    # Pydantic v2: model_dump
    prefs = json.dumps(preferences.model_dump(), indent=2)
    return SYSTEM_PROMPT_TEMPLATE.format(preferences_block=prefs)

def ask_user_preferences() -> UserPreferences:
    print("Before we start, tell me a bit about your preferences (press Enter to skip):")
    name = input("Your name: ").strip() or None
    location = input("Location (city/country): ").strip() or None
    try:
        hours = input("Hours you can spend per week (number, default 10): ").strip()
        hours = float(hours) if hours != "" else 10.0
    except ValueError:
        hours = 10.0
    work_style = input("Preferred work style (focused/pomodoro/short-sessions): ").strip() or "focused"
    fav = input("Favorite topics (comma-separated): ").strip()
    fav_list = [s.strip() for s in fav.split(",")] if fav else []
    prefs = UserPreferences(
        name=name, location=location,
        time_availability_hours_per_week=hours,
        preferred_work_style=work_style,
        favorite_topics=fav_list
    )
    return prefs

def ensure_prompt_qualified(system_prompt: str) -> (str, dict):
    """
    Validates the prompt; if missing criteria, refine and revalidate until all checks pass (or up to 3 tries).
    Returns final_prompt, validation_report
    """
    report = validate(system_prompt)
    tries = 0
    while True:
        # Check if all non-overall keys are True
        keys = [k for k in report.keys() if k != "overall_clarity"]
        if all(report[k] for k in keys):
            return system_prompt, report
        tries += 1
        if tries > 3:
            # give up but return the best we have
            return system_prompt, report
        system_prompt = refine(system_prompt)
        report = validate(system_prompt)

def main():
    # 0. Collect preferences
    prefs = ask_user_preferences()
    system_prompt = build_system_prompt(prefs)
    print("\n[System prompt constructed — now validating against prompt test]\n")

    final_prompt, report = ensure_prompt_qualified(system_prompt)
    print("Prompt validation report:")
    print(json.dumps(report, indent=2))

    # Write README.md including final prompt and report
    demo_text = "Run `python main.py`, enter preferences, then enter your goal (e.g., 'Prepare for ISRO ICRB 2025...')."
    readme_text = generate_readme("Task Breakdown Agent (Qualified Prompt)", final_prompt, report, demo_text)
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme_text)
    print("\nREADME.md written with final prompt and qualification report.\n")

    # Save the final_prompt for transparency
    with open("final_system_prompt.txt", "w", encoding="utf-8") as f:
        f.write(final_prompt)

    # Save preferences to memory
    mem = MemoryStore()
    mem.save_preferences(prefs)

    # 1. Ask for user's complex goal
    print("Now, describe your complex goal (e.g., 'Build a simple portfolio website in 3 weeks'):\n")
    raw_goal = input("Goal: ").strip()
    if not raw_goal:
        print("No goal provided. Exiting.")
        return

    # 2. Perception
    p_in = PerceptionInput(raw_user_goal=raw_goal, preferences=prefs, system_prompt=final_prompt)
    perception_output = perceive(p_in)
    print("\n[REASONING] Step 1: Perception complete. Inferred goal and keywords.")
    print(json.dumps(perception_output.model_dump(), indent=2))

    # 3. Memory summary (simple)
    memory_summary = {"recent_tasks": len(mem.list_tasks())}

    # 4. Decision
    d_in = DecisionInput(perception=perception_output, memory_summary=memory_summary)
    decision_output = decide(d_in)
    print("\n[REASONING] Step 2: Decision complete. Strategy and estimates.")
    print(json.dumps(decision_output.model_dump(), indent=2))

    # If clarification required, ask user
    if decision_output.require_clarification:
        print("\nAgent needs clarification before proceeding:")
        for q in decision_output.clarification_questions:
            print("- " + q)
        print("\nPlease answer the above questions (single-line responses).")
        for q in decision_output.clarification_questions:
            _ = input(q + " ")
        print("Thanks — proceeding with the answers provided in memory (not stored to keep flow simple).")

    # 5. Action (generate plan)
    a_in = ActionInput(decision=decision_output, perception=perception_output)
    final_plan = act(a_in)
    print("\n[TOOL/ACTION] Step 3: Action complete. Final plan below (JSON):\n")
    print(json.dumps(final_plan.model_dump(), indent=2))

    # Save plan to file for demo
    with open("latest_plan.json", "w", encoding="utf-8") as f:
        json.dump(final_plan.model_dump(), f, indent=2)
    print("\nPlan saved to latest_plan.json\n")

    # === New: structured run logging ===
    logger = RunLogger()
    run_record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "preferences": prefs.model_dump(),
        "final_system_prompt": final_prompt,
        "qualifier_report": report,
        "perception": perception_output.model_dump(),
        "decision": decision_output.model_dump(),
        "final_plan": final_plan.model_dump(),
        "memory_record": {
            "task_id": final_plan.task_id,
            "plan_summary": f"Plan with {len(final_plan.steps)} steps, est {final_plan.total_estimated_hours} hrs"
        },
        "summary": f"Generated plan {final_plan.task_id} for goal: {perception_output.inferred_goal}"
    }
    pretty_path = logger.log_run(run_record)
    print(f"Run logged to: {pretty_path}") 
    # === end logging ===



if __name__ == "__main__":
    main()

    