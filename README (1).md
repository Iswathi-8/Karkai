# StudyBuddy
Notes, mock tests and an AI tutor from lecture PDFs and transcripts. Built with AI assistance (Claude).

## Setup
1. In Google Cloud Console, create an OAuth client (Web application). Add the redirect URI
   `https://YOUR-APP.streamlit.app/oauth2callback` (local: `http://localhost:8501/oauth2callback`).
2. Create an API key in the Claude Console and set a spending limit.
3. Upload these files to GitHub.
4. On share.streamlit.io, create an app with `app.py` and paste into Secrets:

```toml
ANTHROPIC_API_KEY = "your-key"

[auth]
redirect_uri = "https://YOUR-APP.streamlit.app/oauth2callback"
cookie_secret = "a-long-random-string"
client_id = "your-google-client-id"
client_secret = "your-google-client-secret"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
```

For local runs, put the same text in `.streamlit/secrets.toml`. Never commit it.
