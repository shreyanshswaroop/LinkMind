# LinkMind

LinkMind is a Streamlit chat app that can answer questions using an AI agent, web search, webpage extraction, and search over text collected during the current session.


## Project Demo
https://github.com/user-attachments/assets/45a7eabe-9827-42c5-9c03-1f348b2815e7





## What it does

- **Chat:** Ask questions in a browser, start new chats, and switch between conversations from the sidebar during the same session.
- **Search:** The agent can search DuckDuckGo for web and news results.
- **Read pages:** It can extract text from a result or a URL you provide.
- **Reuse information:** Extracted text is split into chunks, embedded with `sentence-transformers/all-MiniLM-L6-v2`, and stored in an in-memory FAISS index. The agent can search those chunks with `DBSearch`.

The agent chooses when to use its three tools: `Search`, `OpenLink`, and `DBSearch`. It may also answer directly. The app asks it to cite sources when available, but citations are not guaranteed.

## How it works

```text
Question in Streamlit
        ↓
LangChain agent using a configured chat model
        ├── Search → DuckDuckGo results → open up to 8 pages
        ├── OpenLink → extract text → split and embed → FAISS
        └── DBSearch → retrieve similar saved text chunks
        ↓
Answer shown in Streamlit
```

Chat history is tracked by a session thread ID. The FAISS index and agent checkpoint are held in memory; they are not saved to disk.

## Project structure

| Path | Purpose |
| --- | --- |
| `src/main.py` | Streamlit chat interface and error dialog |
| `src/agents/agent.py` | Model configuration and agent creation |
| `src/tools/web_scraper.py` | Web/news search and webpage extraction |
| `src/tools/preprocess.py` | Document creation and text splitting |
| `src/tools/data.py` | Embeddings and FAISS index |
| `src/tools/relevance_search.py` | Search over saved text chunks |
| `requirements.txt` | Python dependencies |

## Run locally

Use Python 3.10 or newer. From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.

Create a `.env` file in the project directory:

```dotenv
GOOGLE_API_KEY=your_gemini_api_key
MODEL=google_genai:gemini-3.5-flash-lite
```

Get a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey). `MODEL` is optional because the value above is the code's default. If you select another model provider, supply that provider's credentials and a model that supports tool calling. The `.env` file is ignored by Git; keep your key private.

Start the app:

```bash
python -m streamlit run src/main.py
```

Open the local URL printed in the terminal, usually `http://localhost:8501`. The first use of webpage search may download the sentence transformer model for embeddings.


## Current limits

- There is no file upload interface. The document index is populated from opened webpages.
- The chat and FAISS index are in memory and do not persist after the app process ends.
- Search results and page extraction depend on external sites being available.
- `Thought for N seconds` reports elapsed response time; it does not expose the model's reasoning.

## Attribution

Source project: [cricsion/LinkMind](https://github.com/cricsion/LinkMind). This local version's configuration and documentation were updated for Shreyansh.
# LinkMind
