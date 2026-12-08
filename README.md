# Local Factory Operations Assistant

Hands-On Lab — Manufacturing Industry

Build a Streamlit application that helps factory supervisors generate shift summaries, equipment inspection checklists, safety instructions, and maintenance recommendations using a locally hosted Ollama model.

The app is local-first. Ollama is the default model provider, and OpenAI can be selected from the sidebar after adding an API key.

## What students build

- A Streamlit factory operations assistant
- A reusable LLM provider layer
- Ollama chat integration
- Optional OpenAI chat integration
- Prompt templates for common supervisor workflows
- Sidebar controls for plant, department, machine, role, shift, provider, model, temperature, and token limit
- Downloadable Markdown outputs
- Session history for generated documents

## Project structure

```text
local_factory_operations_assistant/
├── app.py
├── llm_service.py
├── prompts.py
├── factory_data.py
├── requirements.txt
├── .env.example
├── README.md
├── LAB_GUIDE.md
└── data/
    ├── factory_profile.json
    ├── machine_catalog.json
    └── sample_shift_notes.md
```

## Setup

From the project root:

```bash
cd /Users/arjunvaid/Desktop/sucess_plan/c3/local_factory_operations_assistant
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Run with Ollama

Start Ollama:

```bash
ollama serve
```

In a second terminal, pull the default model:

```bash
ollama pull llama3.2:3b
```

Run the app:

```bash
streamlit run app.py
```

Open the Streamlit URL shown in the terminal.

## Switch to OpenAI

Edit `.env`:

```env
MODEL_PROVIDER=openai
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

You can also choose `openai` from the Streamlit sidebar while the app is running.

## Lab demo flow

1. Start with Ollama selected in the sidebar.
2. Click **Check Ollama Connection**.
3. Choose **Packaging Conveyor PC-204** as the machine.
4. Select **Shift Summary** and click **Load Example**.
5. Click **Generate** and review the output.
6. Switch to **Inspection Checklist** and generate a checklist for the same machine.
7. Switch to **Safety Instructions** and create instructions for clearing a conveyor jam.
8. Switch to **Maintenance Recommendations** and generate troubleshooting guidance.
9. Show the grounding context and selected prompt template at the bottom of the app.
10. Download the output as Markdown.

## Teaching points

- Local AI is useful when factory data should stay on the supervisor machine.
- Provider switching is easier when model logic is isolated from the UI.
- Prompt templates make AI behavior more predictable than one generic prompt.
- Factory assistants should not invent measurements, incidents, or official safety rules.
- Safety and maintenance outputs should include escalation conditions.

## Troubleshooting

### Ollama is not reachable

Run:

```bash
ollama serve
```

Then check:

```bash
curl http://localhost:11434/api/tags
```

### Model not found

Pull the selected model:

```bash
ollama pull llama3.2:3b
```

Or update the model name in the sidebar.

### OpenAI fails

Confirm `.env` contains:

```env
OPENAI_API_KEY=your_api_key_here
```

Then restart Streamlit.

## Safety note

This lab creates training outputs. It does not replace plant SOPs, manufacturer manuals, EHS rules, qualified maintenance teams, or official safety procedures.
