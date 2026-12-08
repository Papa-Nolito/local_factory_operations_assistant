# Lab Guide: Local Factory Operations Assistant

## Lab title

Local Factory Operations Assistant

## Industry

Manufacturing

## Lab goal

Build a local-first Streamlit assistant that helps factory supervisors generate useful operational documents from shift notes, equipment issues, and safety scenarios.

By the end of this lab, students will have an app that can create:

- Shift summaries
- Equipment inspection checklists
- Safety instructions
- Maintenance recommendations

The default model provider is Ollama, so the assistant can run locally. Students can optionally switch to OpenAI by updating configuration.

---

## Why this lab matters

Factory supervisors often need to write clear handoff notes, safety reminders, inspection checklists, and maintenance follow-ups. These tasks are repetitive but important. A local AI assistant can help draft these documents quickly while keeping operational notes on the local machine.

This lab also teaches an important design pattern: separate the application UI from the model provider logic. That makes the app easier to test, maintain, and switch between local and cloud models.

---

## Step 1: Understand the architecture

The app has four main parts:

| File | Purpose |
|---|---|
| `app.py` | Streamlit user interface |
| `llm_service.py` | Ollama/OpenAI provider adapter |
| `prompts.py` | Prompt templates for each factory workflow |
| `factory_data.py` | Loads plant, machine, and sample shift data |

The assistant works like this:

1. The supervisor selects a plant, department, machine, role, and shift.
2. The supervisor chooses the type of output they need.
3. The app builds a structured prompt.
4. The selected model generates the response.
5. Streamlit displays and saves the output in session history.

---

## Step 2: Install dependencies

```bash
cd /Users/arjunvaid/Desktop/sucess_plan/c3/local_factory_operations_assistant
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

---

## Step 3: Start Ollama

In one terminal:

```bash
ollama serve
```

In another terminal:

```bash
ollama pull llama3.2:3b
```

You can use a different Ollama model, but make sure the sidebar model name matches the pulled model.

---

## Step 4: Run the Streamlit app

```bash
streamlit run app.py
```

In the sidebar, keep the provider set to `ollama`.

Click **Check Ollama Connection** to confirm the local model server is reachable.

---

## Step 5: Generate a shift summary

1. Select **Shift Summary**.
2. Click **Load Example**.
3. Review the sample supervisor notes.
4. Click **Generate**.

The assistant should produce a structured summary with production highlights, safety observations, quality observations, maintenance follow-ups, and handoff notes.

---

## Step 6: Generate an inspection checklist

1. Select **Inspection Checklist**.
2. Use this input:

```text
Create a start-of-shift inspection checklist for the packaging conveyor after two intermittent stoppages during the previous shift.
```

3. Click **Generate**.

Point out to students that the checklist is grounded by the selected machine context from `data/machine_catalog.json`.

---

## Step 7: Generate safety instructions

1. Select **Safety Instructions**.
2. Use this input:

```text
Operators need instructions for responding to a minor conveyor jam near the packaging line.
```

3. Click **Generate**.

The response should include hazards, PPE, stop-work conditions, and escalation instructions.

---

## Step 8: Generate maintenance recommendations

1. Select **Maintenance Recommendations**.
2. Use this input:

```text
Packaging Conveyor PC-204 stopped twice. Operators noticed belt drift, squealing noise, and a warm bearing housing near the drive side.
```

3. Click **Generate**.

Explain that the assistant should recommend safe troubleshooting and escalation, not unsafe repair steps.

---

## Step 9: Show provider switching

To switch to OpenAI:

1. Open `.env`.
2. Add an API key.
3. Set the provider if desired:

```env
MODEL_PROVIDER=openai
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

4. Restart Streamlit or select `openai` in the sidebar.

Teaching point: `app.py` does not directly know how to call Ollama or OpenAI. It only calls `FactoryLLMClient`. This keeps provider-specific code isolated.

---

## Step 10: Student challenge ideas

Ask students to extend the lab with one of these improvements:

- Add a fifth workflow for quality incident reports.
- Save generated outputs to local files.
- Add a plant policy upload area.
- Add a stricter safety validation step before displaying output.
- Add role-specific formatting for operators, engineers, and managers.
- Add a JSON export for shift handoff systems.

---

## Instructor demo script

Start by explaining that this is a local AI use case. In manufacturing, shift notes and machine issues can contain sensitive operational information, so running the model locally is valuable.

Then open the app and show the sidebar. Point out that the selected plant, department, machine, role, and shift become grounding context for the model.

Next, generate the shift summary from the sample notes. Explain that the supervisor does not need perfect writing. They only need accurate notes, and the assistant turns those notes into a structured handoff.

Then generate the inspection checklist and safety instructions. Emphasize that the assistant is helpful, but it must not replace official SOPs or qualified safety guidance.

Finally, open `llm_service.py` and show how provider switching works. Ollama is the default, but OpenAI can be used when cloud models are acceptable.

---

## Expected outcome

Students should understand how to build a practical local AI app with:

- Streamlit UI controls
- Local Ollama model calls
- Optional OpenAI model calls
- Reusable prompt templates
- Structured factory context
- Safety-conscious outputs
