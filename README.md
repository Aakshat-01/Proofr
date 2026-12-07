# Outreach — Cold Email Tool for Indian Startups

Outreach is a minimal single-file Streamlit app that matches your background (from a CV upload or manual entry) against 35 Indian startup founders, explains the match score breakdown, drafts grounded cold emails using deterministic templates, and tracks outreach status with optional JSON backup and restore.

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Cloud

1. Push `app.py` and `requirements.txt` to a GitHub repository.
2. Create a new app in Streamlit Community Cloud pointing to `app.py`.
3. No API keys or Streamlit secrets are required.

## How Test Send Works

On **Review and Send Emails**, expand **Test-send setup (Gmail, session only)** and enter your Gmail address and a [Gmail App Password](https://myaccount.google.com/apppasswords) (`Google Account > Security > App passwords`). Credentials stay in session memory only, are never saved to disk or JSON exports, and test emails always send strictly to your own saved email address (`user_profile["email"]`) — never to startup founders. A **Simulate only** button is also included if you want to demo without credentials.
