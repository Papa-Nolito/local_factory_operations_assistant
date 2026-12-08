"""Streamlit app for the Local Factory Operations Assistant."""

from __future__ import annotations

import streamlit as st

from factory_data import (
    build_factory_context,
    get_departments,
    get_machine_names,
    get_plants,
    get_sample_shift_notes,
)
from llm_service import FactoryLLMClient, LLMServiceError, LLMSettings, check_ollama_connection
from prompts import BASE_SYSTEM_PROMPT, PROMPT_LIBRARY, build_user_prompt


st.set_page_config(
    page_title="Local Factory Operations Assistant",
    page_icon="🏭",
    layout="wide",
)


TASK_HELP = {
    "Shift Summary": "Turn rough supervisor notes into a clean end-of-shift handoff.",
    "Inspection Checklist": "Generate practical checks for equipment, lines, or plant areas.",
    "Safety Instructions": "Draft clear safety steps for common factory tasks and hazards.",
    "Maintenance Recommendations": "Summarize likely causes, safe actions, and escalation points.",
}


EXAMPLE_INPUTS = {
    "Shift Summary": get_sample_shift_notes(),
    "Inspection Checklist": "Create a start-of-shift inspection checklist for the CNC milling cell after a weekend shutdown.",
    "Safety Instructions": "Operators need safety instructions for clearing a minor conveyor jam near the packaging line.",
    "Maintenance Recommendations": "Packaging conveyor PC-204 stopped twice during second shift. Operators noticed belt drift, squealing noise, and a warm bearing housing near the drive side.",
}


if "history" not in st.session_state:
    st.session_state.history = []


st.title("🏭 Local Factory Operations Assistant")
st.caption(
    "A local-first Streamlit lab that uses Ollama by default and can switch to OpenAI when configured."
)

with st.sidebar:
    st.header("Model Settings")

    provider = st.selectbox("Provider", options=["ollama", "openai"], index=0)
    ollama_base_url = st.text_input("Ollama Base URL", value="http://localhost:11434")
    ollama_model = st.text_input("Ollama Model", value="llama3.2:3b")
    openai_model = st.text_input("OpenAI Model", value="gpt-4o-mini")
    temperature = st.slider("Temperature", min_value=0.0, max_value=1.0, value=0.25, step=0.05)
    max_tokens = st.slider("Max Tokens", min_value=300, max_value=1800, value=900, step=100)

    st.divider()
    st.subheader("Factory Context")
    selected_plant = st.selectbox("Plant", get_plants())
    selected_department = st.selectbox("Department", get_departments())
    selected_machine = st.selectbox("Machine / Area", get_machine_names())
    supervisor_role = st.selectbox(
        "Supervisor Role",
        ["Shift Supervisor", "Maintenance Lead", "Production Manager", "Safety Coordinator"],
    )
    shift_name = st.selectbox("Shift", ["Day Shift", "Evening Shift", "Night Shift"])

    st.divider()
    if st.button("Check Ollama Connection"):
        health = check_ollama_connection(ollama_base_url)
        if health["ok"]:
            st.success("Ollama is reachable.")
            if health["models"]:
                st.write("Available models:")
                st.code("\n".join(health["models"]))
        else:
            st.error("Ollama is not reachable.")
            st.caption(health.get("error", "Unknown error"))

    st.info(
        "Default local setup: run `ollama serve`, then `ollama pull llama3.2:3b`. "
        "Use OpenAI only when you intentionally want cloud model calls."
    )

settings = LLMSettings(
    provider=provider,
    ollama_base_url=ollama_base_url,
    ollama_model=ollama_model,
    openai_model=openai_model,
    temperature=temperature,
    max_tokens=max_tokens,
)

factory_context = build_factory_context(
    selected_plant=selected_plant,
    selected_department=selected_department,
    selected_machine=selected_machine,
    supervisor_role=supervisor_role,
    shift_name=shift_name,
)

left_col, right_col = st.columns([0.42, 0.58], gap="large")

with left_col:
    st.subheader("Create Factory Output")
    task_type = st.radio(
        "Choose a workflow",
        options=list(PROMPT_LIBRARY.keys()),
        captions=[TASK_HELP[name] for name in PROMPT_LIBRARY.keys()],
    )

    if st.button("Load Example", use_container_width=True):
        st.session_state.current_input = EXAMPLE_INPUTS[task_type]

    default_text = st.session_state.get("current_input", EXAMPLE_INPUTS[task_type])
    user_input = st.text_area(
        "Supervisor notes, task, or equipment issue",
        value=default_text,
        height=300,
        help="Enter only the facts you want the assistant to use.",
    )

    generate_clicked = st.button("Generate", type="primary", use_container_width=True)

with right_col:
    st.subheader("Assistant Output")

    if generate_clicked:
        if not user_input.strip():
            st.warning("Add supervisor notes or an equipment scenario first.")
        else:
            client = FactoryLLMClient(settings)
            prompt = build_user_prompt(task_type, factory_context, user_input)

            with st.spinner("Generating factory-ready output..."):
                try:
                    result = client.generate(BASE_SYSTEM_PROMPT, prompt)
                    st.session_state.history.insert(
                        0,
                        {
                            "task_type": task_type,
                            "provider": provider,
                            "model": ollama_model if provider == "ollama" else openai_model,
                            "input": user_input,
                            "output": result,
                        },
                    )
                    st.markdown(result)
                    st.download_button(
                        "Download Output as Markdown",
                        data=result,
                        file_name=f"{task_type.lower().replace(' ', '_')}.md",
                        mime="text/markdown",
                    )
                except LLMServiceError as exc:
                    st.error(str(exc))
                    st.markdown(
                        """
                        **Troubleshooting**
                        - For Ollama, run `ollama serve` and pull the selected model.
                        - For OpenAI, add `OPENAI_API_KEY` to your `.env` file.
                        - Confirm the selected model name is correct.
                        """
                    )

    elif st.session_state.history:
        st.markdown(st.session_state.history[0]["output"])
    else:
        st.info("Choose a workflow, review the factory context, then generate an output.")

st.divider()

history_col, prompt_col = st.columns([0.55, 0.45], gap="large")

with history_col:
    st.subheader("Session History")
    if not st.session_state.history:
        st.caption("Generated outputs will appear here during this session.")
    else:
        for item in st.session_state.history[:5]:
            with st.expander(f"{item['task_type']} · {item['provider']} · {item['model']}"):
                st.caption("Input")
                st.write(item["input"])
                st.caption("Output")
                st.markdown(item["output"])

with prompt_col:
    st.subheader("Grounding Context")
    st.caption("This is the plant context sent to the model for the selected workflow.")
    st.code(factory_context, language="json")

    with st.expander("View selected prompt template"):
        st.code(PROMPT_LIBRARY[task_type], language="text")

st.divider()
st.caption(
    "Training lab note: This assistant is for drafting and learning. Always follow official plant SOPs, safety rules, manuals, and qualified maintenance/EHS guidance."
)
