# Enterprise AI Support Agent

AI-powered customer support agent built with FastAPI + Gemini + n8n + Streamlit.

### Features
- Answers from company knowledge base (refund, shipping, warranty)
- Auto ticket creation if answer not found
- n8n workflow automation
- Streamlit chat UI

### Run Locally
```bash
pip install -r requirements.txt
uvicorn main:app --reload
streamlit run app.py