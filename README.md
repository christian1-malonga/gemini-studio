<div align="center">

# ✨ Gemini Studio

**One clean Streamlit app for Google Gemini: multi-turn chat, quick answers and image understanding.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40%2B-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google-Gemini%202.5-8E75B2?logo=googlegemini&logoColor=white)
![Tests](https://img.shields.io/badge/tests-6%20passing-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)

</div>

---

## Features

| Mode | What it does |
|---|---|
| 💬 **Chat** | Multi-turn conversation with streamed answers and memory of the last 40 turns. |
| ❓ **Quick answer** | One question, one answer — ideal for definitions and short explanations. |
| 🖼️ **Vision** | Upload a JPG/PNG/WebP and ask about it, or get a detailed description. |

Also: model picker (Flash, Pro, Flash-Lite), a creativity slider, and an API key field that is used for the session only
and never stored.

## Quick start

```bash
git clone https://github.com/christian1-malonga/AI_PROJECT.git
cd AI_PROJECT
python -m venv .venv
.venv\Scripts\activate          # macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # then paste your key in GEMINI_API_KEY
streamlit run app.py            # → http://localhost:8501
```

Get a free key at [aistudio.google.com/apikey](https://aistudio.google.com/apikey). Without `.env`, you can paste the
key in the sidebar.

## Project structure

```
app.py                 Streamlit interface (sidebar + three modes)
gemini_studio/core.py  ask(), ChatSession, describe_image() — all Gemini calls, testable with a fake client
tests/test_core.py     pytest suite (no network, no key needed)
.streamlit/config.toml theme
```

Keeping every API call in `core.py` means the interface stays thin and the logic is covered by tests:

```bash
pip install -r requirements-dev.txt
pytest
```

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `GEMINI_API_KEY` (or `GOOGLE_API_KEY`) | — | Your Google AI Studio key |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Default model in the picker |

## Author

**Christian Malonga** — [@christian1-malonga](https://github.com/christian1-malonga) · [MIT License](LICENSE)
