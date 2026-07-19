# Cortex Scholar – Multi-Agent Research Assistant

## Project Overview

Cortex Scholar is a multi-agent AI research assistant built with **LangGraph** and **LangChain**. It takes a research topic, runs it through a pipeline of specialized agents — coordination, research, summarization, analysis, and report generation — and produces a professional Markdown report, all accessible through a **Streamlit** UI.

## Folder Structure

```
cortex-scholar/
│
├── agents/
│   ├── coordinator.py
│   ├── researcher.py
│   ├── summarizer.py
│   ├── analyzer.py
│   └── report.py
│
├── tools/
│   └── web_search.py
│
├── utils/
│   ├── config.py
│   └── __init__.py
│
├── tests/
│   └── test_graph.py
│
├── graph.py
├── state.py
├── app.py
├── requirements.txt
├── README.md
└── .env.example
```

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd cortex-scholar
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## API Setup

Cortex Scholar requires API keys for Groq (LLM inference) and Tavily (web search).

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Fill in your keys in `.env`:
   ```
   GROQ_API_KEY=your_actual_groq_key
   TAVILY_API_KEY=your_actual_tavily_key
   ```

3. Get your keys from:
   - Groq: https://console.groq.com/
   - Tavily: https://tavily.com/

**Never commit your `.env` file or real API keys to version control.**

## Running Streamlit

Launch the UI:

```bash
streamlit run app.py
```

Enter a topic and click **Research** to generate a report.

## Running LangGraph

The LangGraph workflow is compiled in `graph.py` as the `graph` object, connecting:

```
Coordinator → Researcher → Summarizer → Analyzer → Report
```

It can be invoked directly (outside Streamlit) for testing or debugging:

```python
from graph import graph

initial_state = {
    "topic": "Your topic here",
    "search_results": [],
    "summary": "",
    "analysis": "",
    "report": "",
    "next": "",
}

result = graph.invoke(initial_state)
print(result["report"])
```

Run the included test to verify the workflow executes end-to-end:

```bash
python tests/test_graph.py
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core language |
| LangGraph | Multi-agent workflow orchestration |
| LangChain | LLM integration framework |
| Streamlit | Web UI |
| Groq API | LLM inference |
| Tavily Search API | Real-time web search |
| python-dotenv | Environment variable management |
