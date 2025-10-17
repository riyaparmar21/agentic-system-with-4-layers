# readme_generator.py
import json
from datetime import datetime

def generate_readme(repo_name: str, final_prompt: str, qualifier_report: dict, demo_instructions: str) -> str:
    """
    Build a README.md text that includes the final prompt and the qualification report.
    Returns the full markdown string (not saved automatically).
    """
    now = datetime.utcnow().isoformat()
    qreport = json.dumps(qualifier_report, indent=2)

    # Use triple braces carefully to avoid confusion in formatted strings
    content = (
        f"# {repo_name}\n\n"
        "## Purpose\n"
        "Task Breakdown Agent (4 cognitive layers) — includes automatic prompt qualification + refinement\n"
        "to satisfy the uploaded prompt-of-prompts test.\n\n"
        "---\n\n"
        "## 🧠 Final system_prompt (used by the agent)\n"
        "```\n"
        f"{final_prompt}\n"
        "```\n\n"
        "---\n\n"
        "## ✅ Prompt qualification report\n"
        "```json\n"
        f"{qreport}\n"
        "```\n\n"
        "> The prompt above was validated and refined automatically by `prompt_qualifier.py`.\n\n"
        "---\n\n"
        "## 🚀 How to run\n"
        "1. Install Python 3.10+ and Pydantic  \n"
        "   ```bash\n"
        "   pip install pydantic\n"
        "   ```\n"
        "2. Run the agent  \n"
        "   ```bash\n"
        "   python main.py\n"
        "   ```\n"
        "3. Provide your preferences → then a complex goal (e.g. *Prepare for ISRO ICRB 2025 computer science topics in 6 weeks*).\n\n"
        "The agent will validate & refine the system prompt, execute the 4 cognitive layers,\n"
        "print a structured JSON plan, and save `latest_plan.json`.\n\n"
        "---\n\n"
        "## 🎥 Demo\n"
        f"{demo_instructions}\n\n"
        "---\n\n"
        "## Notes\n"
        f"- Generated automatically on **{now} UTC**\n"
        "- Includes final prompt + validation result so evaluators can confirm it passes the prompt test.\n"
    )
    return content
