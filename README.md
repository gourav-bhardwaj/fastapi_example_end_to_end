# FastAPI Example End-to-End

This project uses uv to manage dependencies and run the app.

## Prerequisites

- Python 3.11 or newer
- uv installed on your machine

If uv is not installed yet, install it with:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then restart your terminal or reload your shell configuration.

## 1. Install dependencies

From the project root, run:

```bash
uv sync
```

This will create a virtual environment and install the dependencies listed in pyproject.toml.

## 2. Configure environment variables

Create a .env file in the project root with the required values:

```bash
cat > .env <<'EOF'
CRYPT_SECRET_KEY=change-me
OAUTH_CLIENT_ID=your-google-client-id
OAUTH_CLIENT_SECRET=your-google-client-secret
OAUTH_DOMAIN=your-google-domain
POST_LOGOUT_REDIRECT_URI=http://localhost:8000
EOF
```

Replace the placeholder values with your actual Google OAuth configuration.

## 3. Start the app

Run the app with:

```bash
uv run python main.py
```

You can also start it with Uvicorn directly:

```bash
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 4. Open the app

Open your browser at:

```text
http://localhost:8000
```

## Useful commands

- Reinstall dependencies:

```bash
uv sync
```

- Run the app in development mode:

```bash
uv run uvicorn main:app --reload
```
