# Website Guide (Colab + n8n + Google AI Studio)

## 1. Colab chalayein
Apne purane cells order se chalayein (upload, train, servers, tunnel). Tunnel wale cell se URL aur Value note karein.
Agar session naya hai to URL aur Value dono badal jayenge.

## 2. n8n mein workflow
1. Create Workflow > menu (...) > Import from File > website_workflow.json
2. "Predict via MCP" aur "MCP Tools" DONO mein: URL paste karein (/mcp ke saath), aur Header Auth credential chunein (Name: x-api-key, Value: Colab wali).
3. "Gemini Model" mein API key wala credential banayein (https://aistudio.google.com/apikey) aur list se model chunein.
4. Save, phir Publish / Activate karein.

## 3. Do URL copy karein
- "Website Webhook" > Production URL (Test URL nahi)
- "Website Chat" > Chat URL

## 4. Google AI Studio
https://aistudio.google.com > Build. Neeche wala prompt paste karein, pehle dono URL badal dein.

---- PROMPT START ----
Build a responsive React website "Student Dropout Early-Warning System" with separate pages and a navigation bar. Do NOT use the Gemini API in the website and do NOT show fake or mock predictions.

PREDICTION_URL = "PASTE_WEBHOOK_PRODUCTION_URL"
CHAT_URL = "PASTE_CHAT_URL"

Page 1, Home: what the system does and the flow Website > n8n > MCP server > FastAPI > ML model.

Page 2, MCP Prediction Service: show the tool name predict_dropout and a form with number fields: course (default 9500), daytime_attendance (0/1), previous_grade (0-200), admission_grade (0-200), age (15-100), scholarship_holder (0/1), fees_up_to_date (0/1), debtor (0/1), units_enrolled, units_evaluations, units_approved, sem1_grade (0-20). POST them as flat JSON to PREDICTION_URL.
Read the response: d = Array.isArray(res) ? res[0] : res; r = d.structuredContent?.result ?? d.structuredContent ?? d.content[0].text; if r is a string, JSON.parse it. r has prediction, dropout_probability (0-1), risk_level, note.
Show a result card, a risk gauge, a Dropout vs Graduate probability donut chart, and a bar chart of units enrolled vs approved. Keep a session history table and a bar chart of past probabilities. Show a clear message on errors.

Page 3, Chatbot: POST {"action":"sendMessage","sessionId":<random id kept for the session>,"chatInput":<message>} to CHAT_URL and display the "output" field.

Page 4, Model Insights, using only these real values: training split 60.8% graduate, 39.2% dropout (pie). Cross-validation ROC-AUC: Logistic Regression 0.930, Random Forest 0.928, Gradient Boosting 0.929 (bar). Test ROC-AUC 0.95, accuracy 0.90. Confusion matrix: actual graduate 404 correct, 38 wrong; actual dropout 246 correct, 38 wrong.

Use Recharts. Footer: "Trained on Portuguese data. Use only to offer support."
---- PROMPT END ----

## 5. Test
- Prediction page: form bhar kar submit karein. Result aur charts aane chahiye.
- Chatbot page: "Predict dropout risk: course 9500, daytime_attendance 1, previous_grade 130, admission_grade 125, age 20, scholarship_holder 0, fees_up_to_date 0, debtor 1, units_enrolled 7, units_evaluations 8, units_approved 2, sem1_grade 10.5"

## Masle
- "Failed to fetch": workflow Publish nahi, ya Test URL use kiya hai.
- "Prediction failed": Colab band hai, ya URL / key purani hai.
- Website ke links public hain, is liye sirf farzi student data use karein.
