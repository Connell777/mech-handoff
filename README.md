# Mechanical Analyst Agent (V1) Vector Pipeline testing

Automating the Extraction of Mechanical Equipment Schedules from Construction Drawings

## The Problem
In mechanical contracting, the "Handoff" between Estimation and Project Management is a critical failure point. 
- Estimators count widgets.
- Project Managers buy specs.
- The details (Voltage, BMS Scope, Liner Type) are buried in footnotes on drawings.

Missing a single note (e.g., "All VAVs require 277V") can cost tens of thousands of dollars in change orders and delays. Humans are great at strategy but bad at staring at 500-page PDF sets looking for one specific number.

## The Solution: "Analyst Agent"
This repository contains a proven AI Agent designed to audit mechanical drawings. Unlike generic OCR tools, this agent acts as a **Senior Mechanical Estimator**:
1.  **Reads the Tables:** Extracts structured data (CFM, Dimensions, Tags).
2.  **Flattens Complexity:** Normalizes nested headers and messy formatting.
3.  **Hunts for Traps:** Specifically scans "Notes" and "Remarks" for high-risk scope items (Voltage, Controls, Insulation).

## Architecture
We use **Promptfoo** as our "Lab" to test and grade the AI's performance before deploying it to production.

### The Stack
-   **Engine:** Python (Logic) + YAML (Configuration)
-   **Framework:** Promptfoo (Eval & Testing)
-   **Models Tested:** Claude 3.5 Sonnet, Gemini 1.5 Pro, Grok Beta

### Directory Structure
```text
mech-analyst/
├── .env                        # API Keys (Not committed)
├── promptfooconfig.yaml        # The Test Runner Configuration
├── prompts/
│   └── equipment_analyst.py    # The Brain: Formatting logic for different AI models
└── tests/
    └── hvac/
        ├── images/             # Raw Construction Drawings (PNG)
        ├── vav_suites.yaml     # The Test Case Definitions
        └── assert_vav.py       # The Grader: Enforces "Gold Standard" accuracy
```

##  How to Run

1. Install Dependancies
```
npm install -g promptfoo
pip install typing
```
2. Set Keys: Add your API keys to .env
```
ANTHROPIC_API_KEY=sk-...
GOOGLE_API_KEY=AIza...
XAI_API_KEY=xai-...
```

3. Run the Eval:
```
npx promptfoo@latest eval
```
4. View the Eval:
```
npx promptfoo view
```
## Validation Logic
We don't just check if the code runs. We grade the Mechanical Accuracy:
Voltage Trap: Does the AI catch the "120/1" note hidden in the footer?
Scope Gap: Does it identify that Controls are furnished by BMS (Contract vs. Drawing check)?
Precision: Does the CFM for VAV-29-3 match the schedule exactly?

## Future Roadmap: The "Handoff Engine"
### Phase 1: Drawing Analysis (Done)
Extract equipment schedules (VAVs, FCUs, RTUs).
Identify "Global Notes" that affect procurement (Voltages, Liners, Manufacturers).

### Phase 2: Contract & Spec Ingestion (Next Up)
Ingest PDF Contracts/Scopes.
Logic: "The Drawings say Provide Thermostats, but the Contract Exclusion says Controls by Others."
Output: Flag this discrepancy immediately for the PM.

### Phase 3: The "PM Dashboard"
Generate a unified Procurement Log (What needs to be bought).
Generate a Risk Register (conflicts between Drawings and Specs).
Automate the "Scope Split" sheet (Mechanical vs. Electrical vs. Controls).
