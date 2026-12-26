# GradGuard
Spot the risk. Save the future.

A Student Dropout Early-Warning System that estimates dropout risk after the first semester, so advisors can offer support early.

Live website: https://gradguard.ai.studio
(Predictions work only while the Colab server is running.)

## Architecture
Website -> n8n Webhook -> n8n MCP Client -> n8n MCP Server Trigger -> FastAPI (Google Colab) -> ML model

Chatbot: Website -> n8n Chat Trigger -> AI Agent (Gemini) -> MCP Client Tool -> same MCP server

## Tools used
Python, scikit-learn, FastAPI, Google Colab, Cloudflare Tunnel, n8n, Google Gemini, Google AI Studio

## Files
- train.py: data cleaning, EDA, model training and evaluation
- api/main.py: FastAPI prediction service
- GradGuard.ipynb: Colab notebook used to run the system
- n8n_mcp_server.json: MCP server built in n8n
- n8n/: website and test workflows
- mcp_server/server.py and test_mcp.py: earlier Python version of the MCP server, with its test
- dataset/data.csv: raw data

## Results
Logistic Regression: test ROC-AUC 0.95, accuracy 0.90, dropout recall 0.87.

## Data
UCI "Predict Students' Dropout and Academic Success", CC BY 4.0 (Realinho et al., 2021).

## Limitations
The data is from Portugal, so the model needs local data before real use. Use predictions only to offer support, never to penalize a student.
