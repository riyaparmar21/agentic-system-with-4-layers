# prompt_qualifier.py
from typing import Dict, Any, List

CHECKS = {
    "explicit_reasoning": ["step-by-step", "reason step", "explain your thinking", "Step 1", "Step 2"],
    "structured_output": ["JSON", "Final output MUST", "schema", "structured output", "output MUST be a JSON"],
    "tool_separation": ["REASONING", "TOOL/ACTION", "separate", "separation"],
    "conversation_loop": ["clarif", "clarification", "ask", "wait for user", "conversation loop"],
    "instructional_framing": ["example", "examples", "format", "provide examples"],
    "internal_self_checks": ["self-check", "sanity", "verify", "self check", "self-checks"],
    "reasoning_type_awareness": ["reasoning type", "tag the reasoning", "tag reasoning types", "type of reasoning"],
    "fallbacks": ["fallback", "if uncertain", "require_clarification", "fallbacks", "when unsure"],
    "overall_clarity": ["clear", "concise", "structured"]
}

def _contains_any(text: str, keywords: List[str]) -> bool:
    t = text.lower()
    return any(k.lower() in t for k in keywords)

def validate(system_prompt: str) -> Dict[str, Any]:
    """
    Returns a dict matching the prompt_of_prompts-3.md review format.
    """
    results: Dict[str, Any] = {}
    # Binary checks
    for key, kws in CHECKS.items():
        if key == "overall_clarity":
            continue
        results[key] = _contains_any(system_prompt, kws)

    # overall_clarity text
    passed = sum(1 for k in results if results[k])
    total = len(results)
    if passed == total:
        overall = "Excellent: prompt includes all required items."
    else:
        missing = [k for k, v in results.items() if not v]
        overall = f"Missing checks: {missing}. Prompt should explicitly include those requirements."
    results["overall_clarity"] = overall
    return results

def refine(system_prompt: str) -> str:
    """
    Append explicit clauses for any missing criteria so final prompt will pass.
    """
    report = validate(system_prompt)
    additions = []
    if not report["explicit_reasoning"]:
        additions.append("Always reason step-by-step and label each step (Step 1, Step 2...).")
    if not report["structured_output"]:
        additions.append("Final output MUST be a JSON object with the schema: {title, task_id, steps[], milestones[], total_estimated_hours, verification_checks}.")
    if not report["tool_separation"]:
        additions.append('Separate reasoning and execution sections. Label reasoning sections as "REASONING" and execution as "TOOL/ACTION".')
    if not report["conversation_loop"]:
        additions.append("If information is missing, produce a 'require_clarification': true with explicit follow-up questions and wait for user input before proceeding.")
    if not report["instructional_framing"]:
        additions.append("Provide examples of desired outputs and show one short example output.")
    if not report["internal_self_checks"]:
        additions.append("After producing final output include at least 2 sanity/self-checks explaining why the plan is valid.")
    if not report["reasoning_type_awareness"]:
        additions.append("Tag reasoning types used (e.g., heuristics, estimation, decomposition) after each reasoning block.")
    if not report["fallbacks"]:
        additions.append("If uncertain or a tool fails, set 'require_clarification': true and list fallback steps.")
    # Add pref block requirement if not included
    if "preferences" not in system_prompt.lower():
        additions.append("Embed user preferences as JSON in the prompt so agent uses them in reasoning.")
    if additions:
        refined = system_prompt.strip() + "\n\n# Auto-added requirements to satisfy prompt test:\n" + "\n".join(additions) + "\n"
    else:
        refined = system_prompt
    return refined
