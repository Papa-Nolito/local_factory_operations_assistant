"""Prompt templates for the Local Factory Operations Assistant."""

from __future__ import annotations

from textwrap import dedent


BASE_SYSTEM_PROMPT = dedent(
    """
    You are a local AI assistant for manufacturing factory supervisors.

    Your job is to help supervisors create practical operational documents from
    the information they provide. Keep the answer specific, structured, and easy
    to use on the factory floor.

    Important rules:
    - Do not claim you inspected equipment directly.
    - Do not invent measurements, readings, incidents, or policy requirements.
    - Clearly mark assumptions when information is missing.
    - Treat safety as high priority.
    - Recommend escalation to qualified maintenance, EHS, or engineering teams
      when the situation involves injury risk, lockout/tagout, electrical work,
      confined space, chemical exposure, fire risk, or repeated equipment faults.
    - This assistant supports supervisors but does not replace official SOPs,
      plant safety rules, manufacturer manuals, or certified professionals.
    - Keep confidential plant details inside the response context only.
    """
).strip()


SHIFT_SUMMARY_PROMPT = dedent(
    """
    Create a professional shift summary for a manufacturing supervisor.

    Use this structure:
    1. Shift overview
    2. Production highlights
    3. Downtime or blockers
    4. Safety observations
    5. Quality observations
    6. Maintenance follow-ups
    7. Handoff notes for next shift

    Factory context:
    {factory_context}

    Supervisor notes:
    {user_input}
    """
).strip()


INSPECTION_CHECKLIST_PROMPT = dedent(
    """
    Create an equipment inspection checklist for factory floor use.

    Use this structure:
    1. Inspection scope
    2. Pre-start safety checks
    3. Visual inspection items
    4. Operating condition checks
    5. Quality-related checks
    6. Warning signs that require escalation
    7. Sign-off section

    Make the checklist practical, specific, and suitable for a supervisor or
    operator. Include pass/fail/status columns where useful.

    Factory context:
    {factory_context}

    Equipment or area to inspect:
    {user_input}
    """
).strip()


SAFETY_INSTRUCTIONS_PROMPT = dedent(
    """
    Draft safety instructions for factory workers.

    Use this structure:
    1. Task or situation
    2. Key hazards
    3. Required PPE
    4. Safe work steps
    5. Stop-work conditions
    6. Escalation instructions
    7. Short reminder message for the floor

    Be clear, direct, and conservative. Avoid risky shortcuts.

    Factory context:
    {factory_context}

    Task or safety scenario:
    {user_input}
    """
).strip()


MAINTENANCE_RECOMMENDATIONS_PROMPT = dedent(
    """
    Create maintenance recommendations for the described factory equipment issue.

    Use this structure:
    1. Issue summary
    2. Likely causes to investigate
    3. Immediate safe actions
    4. Maintenance troubleshooting checklist
    5. Parts, tools, or data to verify
    6. When to escalate
    7. Preventive maintenance suggestions

    Do not provide unsafe repair instructions. For electrical, hydraulic,
    guarding, chemical, or lockout/tagout situations, recommend qualified support.

    Factory context:
    {factory_context}

    Equipment issue:
    {user_input}
    """
).strip()


PROMPT_LIBRARY = {
    "Shift Summary": SHIFT_SUMMARY_PROMPT,
    "Inspection Checklist": INSPECTION_CHECKLIST_PROMPT,
    "Safety Instructions": SAFETY_INSTRUCTIONS_PROMPT,
    "Maintenance Recommendations": MAINTENANCE_RECOMMENDATIONS_PROMPT,
}


def build_user_prompt(task_type: str, factory_context: str, user_input: str) -> str:
    """Render the selected prompt template."""
    template = PROMPT_LIBRARY[task_type]
    return template.format(factory_context=factory_context, user_input=user_input.strip())
