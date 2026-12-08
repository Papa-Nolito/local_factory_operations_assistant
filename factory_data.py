"""Factory data helpers used by the Streamlit app."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from llm_service import pretty_json

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"


def load_json_file(filename: str) -> Dict[str, Any]:
    path = DATA_DIR / filename
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def load_text_file(filename: str) -> str:
    path = DATA_DIR / filename
    with path.open("r", encoding="utf-8") as file:
        return file.read()


def load_factory_profile() -> Dict[str, Any]:
    return load_json_file("factory_profile.json")


def load_machine_catalog() -> List[Dict[str, Any]]:
    data = load_json_file("machine_catalog.json")
    return data.get("machines", [])


def build_factory_context(
    selected_plant: str,
    selected_department: str,
    selected_machine: str,
    supervisor_role: str,
    shift_name: str,
) -> str:
    """Build compact JSON context to ground the model response."""
    profile = load_factory_profile()
    machines = load_machine_catalog()

    matching_machine = next(
        (machine for machine in machines if machine.get("machine_name") == selected_machine),
        None,
    )

    context = {
        "plant": selected_plant,
        "department": selected_department,
        "machine": matching_machine or selected_machine,
        "supervisor_role": supervisor_role,
        "shift": shift_name,
        "factory_profile": profile,
    }
    return pretty_json(context)


def get_departments() -> List[str]:
    return load_factory_profile().get("departments", [])


def get_plants() -> List[str]:
    return load_factory_profile().get("plants", [])


def get_machine_names() -> List[str]:
    return [machine["machine_name"] for machine in load_machine_catalog()]


def get_sample_shift_notes() -> str:
    return load_text_file("sample_shift_notes.md")
