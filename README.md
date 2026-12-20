<div align="center">

# Gemini Studio

**Multimodal generative-AI workspace on Google Gemini: streaming multi-turn chat, single-shot Q&A and image understanding.**

Clean separation between interface and model logic · Fully testable without network access

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.40%2B-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Gemini](https://img.shields.io/badge/Google-Gemini%202.5-8E75B2?style=flat-square&logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![Multimodal](https://img.shields.io/badge/multimodal-text%20%2B%20vision-6E7781?style=flat-square)](#capabilities)
[![Tests](https://img.shields.io/badge/tests-6%20passing-2EA44F?style=flat-square)](#testing)
[![License](https://img.shields.io/badge/license-MIT-0A66C2?style=flat-square)](LICENSE)

[Overview](#overview) · [Capabilities](#capabilities) · [Architecture](#architecture) · [Quick start](#quick-start) · [Configuration](#configuration) · [Testing](#testing)

</div>

---

## Overview

Gemini Studio brings the three most common generative-AI workflows into one interface: a conversational assistant,
fast single-question answers, and visual question answering over images. All model calls are isolated in a small,
typed core module, so the user interface stays thin and every behaviour is covered by tests that run without an API key.

## Capabilities

| Mode | Description | Model call |
|---|---|---|
| Chat | Multi-turn conversation with token streaming and bounded memory (40 most recent messages) | `generate_content_stream` |
| Quick answer | One question, one concise answer, suited to definitions and short explanations | `generate_content` |
| Vision | Upload a JPG, PNG or WebP image, then ask a question about it or request a detailed description | `generate_content` with image and text parts |

**Controls**

- Model selection: Gemini 2.5 Flash (default), 2.5 Pro and 2.5 Flash-Lite.
- Creativity slider mapped to sampling temperature.
- API key field used for the current session only and never written to disk.

## Architecture

```mermaid
flowchart TB
    subgraph UI["Streamlit interface (app.py)"]
        SB[Sidebar<br/>key, model, temperature, mode]
        CH[Chat]
        QA[Quick answer]
        VI[Vision]
    end
    subgraph Core["gemini_studio/core.py"]
        CS[ChatSession<br/>history and streaming]
        AS[ask]
        DI[describe_image]
        CF[Shared generation config<br/>system instruction, temperature]
    end
    CH --> CS
    QA --> AS
    VI --> DI
    CS & AS & DI --> CF
    CF --> API[Google Gemini API<br/>google-genai SDK]
```

| Design decision | Rationale |
|---|---|
| All API calls in `core.py` | The interface contains no model logic and can be replaced without touching it |
| Client injected as a parameter | Tests use a fake client, so they need neither network access nor a key |
| Bounded chat history | Keeps latency and token cost predictable in long sessions |
| Session-only API key | No credential is persisted by the application |

## Quick start

```bash
git clone https://github.com/christian1-malonga/gemini-studio.git
cd gemini-studio
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py               # http://localhost:8501
```

Create a free key at [Google AI Studio](https://aistudio.google.com/apikey), then either set it as an environment
variable or paste it in the sidebar.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` (or `GOOGLE_API_KEY`) | none | Google AI Studio key |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Default model in the selector |

## Testing

```bash
pip install -r requirements-dev.txt
pytest
```

| Test | Verified behaviour |
|---|---|
| Quick answer | The question is sent with the system instruction |
| Validation | Empty questions are rejected |
| Chat | Replies are streamed and appended to the history |
| Memory bound | History is capped at the configured length |
| Vision | A default prompt is used when the user gives none |
| Credentials | A missing key produces a clear error |

## Project structure

```
gemini-studio/
├── app.py                    Streamlit interface
├── gemini_studio/
│   └── core.py               ask, ChatSession, describe_image
├── tests/
│   └── test_core.py          Test suite (fake client)
├── .streamlit/config.toml    Theme
└── requirements.txt          Dependencies
```

## Roadmap

- [ ] Document question answering over uploaded PDFs
- [ ] Structured output mode with JSON schemas
- [ ] Conversation export to Markdown
- [ ] Deployment on Streamlit Community Cloud with secrets management

## License

Released under the [MIT License](LICENSE).

## Author

**Christian Malonga** — AI Engineer · [GitHub](https://github.com/christian1-malonga)
