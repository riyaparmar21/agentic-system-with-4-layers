# Task Breakdown Agent (Qualified Prompt)

## Purpose
Task Breakdown Agent (4 cognitive layers) — includes automatic prompt qualification + refinement
to satisfy the uploaded prompt-of-prompts test.

---

## 🧠 Final system_prompt (used by the agent)
```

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
{
  "name": "riya",
  "location": "india",
  "time_availability_hours_per_week": 20.0,
  "preferred_work_style": "pomodoro",
  "favorite_topics": [
    "dsa"
  ]
}
End of system prompt.

```

---

## ✅ Prompt qualification report
```json
{
  "explicit_reasoning": true,
  "structured_output": true,
  "tool_separation": true,
  "conversation_loop": true,
  "instructional_framing": true,
  "internal_self_checks": true,
  "reasoning_type_awareness": true,
  "fallbacks": true,
  "overall_clarity": "Excellent: prompt includes all required items."
}
```

> The prompt above was validated and refined automatically by `prompt_qualifier.py`.

---

## 🚀 How to run
1. Install Python 3.10+ and Pydantic  
   ```bash
   pip install pydantic
   ```
2. Run the agent  
   ```bash
   python main.py
   ```
3. Provide your preferences → then a complex goal (e.g. *Prepare for ISRO ICRB 2025 computer science topics in 6 weeks*).

The agent will validate & refine the system prompt, execute the 4 cognitive layers,
print a structured JSON plan, and save `latest_plan.json`.

---

## 🎥 Demo
Run `python main.py`, enter preferences, then enter your goal (e.g., 'Prepare for ISRO ICRB 2025...').

---

## Notes
- Generated automatically on **2025-10-17T07:58:24.566910 UTC**
- Includes final prompt + validation result so evaluators can confirm it passes the prompt test.
