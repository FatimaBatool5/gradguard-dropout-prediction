# GradGuard
Spot the risk. Save the future.

Live website: https://gradguard.ai.studio
(Predictions work only while the Colab server is running.)
# Student Dropout Early-Warning System

Predicts dropout risk after semester 1.
Flow: n8n -> MCP Client node -> (Cloudflare tunnel) -> MCP server :8001 -> FastAPI :8000 -> model

## Files
- train.py: data cleaning, EDA, model comparison, saving (Phases 2-4)
- api/main.py: FastAPI (Phase 5)
- mcp_server/server.py: MCP tools check_api_health, predict_dropout (Phase 6)
- test_mcp.py: end-to-end test
- n8n/workflow.json: n8n workflow
- notebooks/model_training.ipynb: Colab version
- dataset/data.csv: UCI raw data. train.py creates dataset.csv
- models/, eda/: created by train.py

## Setup (VS Code terminal, Command Prompt, Python 3.11+)
    cd Real_World_ML_Project
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python train.py
Close each chart window if one opens. Charts are also saved in eda/.

## Run
Terminal 1:
    venv\Scripts\activate
    uvicorn api.main:app --port 8000
Open http://127.0.0.1:8000/docs, choose POST /predict, "Try it out", and paste:

    {"course":9500,"daytime_attendance":1,"previous_grade":130,"admission_grade":125,"age":20,"scholarship_holder":0,"fees_up_to_date":0,"debtor":1,"units_enrolled":7,"units_evaluations":8,"units_approved":2,"sem1_grade":10.5}

Expected: Dropout, probability about 0.998, High.

Terminal 2 (choose your own long random key):
    venv\Scripts\activate
    set MCP_API_KEY=change-this-long-key
    python mcp_server/server.py
PowerShell: $env:MCP_API_KEY="change-this-long-key"

Terminal 3 (test):
    venv\Scripts\activate
    set MCP_API_KEY=change-this-long-key
    python test_mcp.py
Expected: two tools listed, one prediction, one invalid-input error.

## Tunnel (needed because n8n Cloud cannot reach your localhost)
    winget install --id Cloudflare.cloudflared
Open a new terminal:
    cloudflared tunnel --url http://localhost:8001 --http-host-header localhost:8001
Copy the https://....trycloudflare.com address. It changes on every restart.
Only the MCP port is exposed, and it requires the key. Use test data, not real student records.

## n8n
1. New workflow, menu, Import from File: n8n/workflow.json
2. Open "Predict via MCP". Set the URL to https://YOUR-TUNNEL.trycloudflare.com/mcp
3. Create a Header Auth credential: Name = x-api-key, Value = your key
4. Execute workflow. Success goes to Result, failures to Error.
If n8n runs on the same PC (not in Docker), skip the tunnel and use http://127.0.0.1:8001/mcp
Optional chat use: add an AI Agent with a chat model and the "MCP Client Tool" node with the same URL and credential.

## Common errors
- 401 unauthorized: the key in n8n and in Terminal 2 differ
- Prediction API unreachable: Terminal 1 is not running
- 421 Invalid Host header: start cloudflared with --http-host-header
- 422 / Invalid input: check ranges; unknown course codes are rejected
- model.pkl not found: run train.py first, and start uvicorn from the project folder
- MCP Client node missing: update n8n
- Import error for FastMCP: pip install "mcp>=1.27,<2"

## Data and findings
Source: UCI "Predict Students' Dropout and Academic Success", CC BY 4.0 (Realinho et al., 2021).
4424 rows, no missing values or duplicates. 3630 rows after removing "Enrolled".
About 39% of training students dropped out. Fewer passed courses, lower grades and unpaid fees go with higher dropout.

Features: course (code), daytime_attendance (1 day, 0 evening), previous_grade and admission_grade (0-200), age, scholarship_holder, fees_up_to_date, debtor (1 yes), units_enrolled, units_evaluations, units_approved (semester 1 courses), sem1_grade (0-20). Target: 1 dropout, 0 graduate.

## Results
Logistic Regression: cross-validation ROC-AUC 0.930 (train 0.935), test ROC-AUC 0.95, accuracy 0.90, dropout recall 0.87.
Without fee/debtor columns: validation 0.917.

## Limitations
Portuguese data, so retrain before using elsewhere. Risk cut-offs (0.3, 0.6) are illustrative. The timing of fee/debtor records is unknown. Use only to offer support.
