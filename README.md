<p align="center">
  <img src="Main.jpg" width="100%">
</p>

# 🤖 Enterprise AI Support Agent

AI powered customer support agent built with Python, FastAPI, Gemini and n8n

## ✨ Features
- Chats in Roman Urdu / English
- Answers with Google Gemini from company knowledge base (refund, shipping, warranty)
- Auto ticket creation if answer not found
- Connected with n8n Workflow
- Built with FastAPI + Streamlit + Python

## 🔄 n8n Workflow
<img src="screenshot-n8n.PNG" width="100%">

## 💬 Real Output

### Output 1
<img src="Output%201.PNG" width="100%">

### Output 2
<img src="output%202.PNG" width="100%">

### Main UI
<img src="Main.jpg" width="100%">

## 🚀 How to Run
```bash
pip install -r requirements.txt
uvicorn main:app --reload
streamlit run UI.py