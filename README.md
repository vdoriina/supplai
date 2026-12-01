# SupplAi Python prototype

## Run on your Mac in VS Code

Open this folder in VS Code and open Terminal → New Terminal. Use Python 3.9 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local address printed in the terminal. The fictional sample walkthrough works without an API key or a paid request. It uses fixed sample results to demonstrate review and download.

## Enable real AI extraction

Copy `.env.example` to `.env` in this folder. Set `OPENAI_API_KEY` to your own API key. API usage is billed separately from ChatGPT subscriptions. `OPENAI_MODEL` defaults to `gpt-4.1-mini` and can be changed to a model supporting Responses structured outputs. Restart Streamlit after changing the file. Keep `.env` private.

Select AI extraction, review the text, and explicitly approve the request. Only the edited text and requested field names are sent to OpenAI. The request uses `store=False`. This does not guarantee zero provider retention.

## Included

- Text-based PDF reading, with size, page and text limits.
- Local text review before an AI request.
- Structured extraction with missing-value handling and source quotations.
- Evidence presence checks and editable answers.
- Review confirmation before CSV download.
- Session reset and invalidation of results when inputs change.

## Current limits

This is a local student prototype. It has no user accounts, database, automatic redaction, OCR, emissions calculator, formal ESG compliance mapping or seven-day deletion system. Source quotations are checked for text presence; users must verify accuracy and context. Uploads and results are held in Streamlit session memory. Session reset clears app state, but is not a secure-erasure guarantee. Hosting and API provider retention must be assessed before using confidential documents. No API call is made in the sample walkthrough.

To connect your existing Google Apps Script landing page later, deploy this app and link its Document Portal button to the deployed address. This project does not change that website.
