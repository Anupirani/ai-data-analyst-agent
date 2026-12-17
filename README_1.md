# 📊 AI Data Analysis Agent (free Groq API)

An AI data analysis agent built with the Agno agent framework and an open-weight model served by Groq's free tier (default `openai/gpt-oss-120b`). It lets you analyze CSV and Excel files through natural language queries, using DuckDB for fast SQL processing, so no SQL knowledge is needed. **No paid account is required.**

Original tutorial this was adapted from: [Build an AI Data Analysis Agent](https://www.theunwindai.com/p/build-an-ai-data-analysis-agent)

> **Change from the original:** OpenAI `gpt-4o` was replaced with a Groq-hosted model (free API key). `openpyxl` was added to the requirements (needed to read `.xlsx` files), and the strict `numpy`/`streamlit`/`openai` version pins were removed so the project installs on current Python versions.

## Features

- 📤 **File Upload Support**:
  - Upload CSV and Excel (.xlsx) files
  - Automatic date and numeric type detection

- 💬 **Natural Language Queries**:
  - Convert natural language questions into SQL queries
  - Get instant answers about your data
  - No SQL knowledge required

- 🔍 **Analysis**:
  - Aggregations, filtering and sorting
  - Statistical summaries

- 🎯 **Interactive UI**:
  - Streamlit interface
  - Real-time query processing
  - Model name editable in the sidebar

## How to Run

1. **Setup Environment**
   ```bash
   # Clone the repository
   git clone https://github.com/Shubhamsaboo/awesome-llm-apps.git
   cd awesome-llm-apps/starter_ai_agents/ai_data_analysis_agent

   # Install dependencies
   python -m pip install -r requirements.txt
   ```

2. **Configure the API key**
   - Get a free key from [Groq Console](https://console.groq.com/keys) (no credit card needed).
   - Optional: set it as an environment variable so the sidebar field is pre-filled:
     - macOS/Linux: `export GROQ_API_KEY="your-key"`
     - Windows PowerShell: `$env:GROQ_API_KEY="your-key"`

3. **Run the Application**
   ```bash
   python -m streamlit run ai_data_analyst.py
   ```

## Usage

1. Launch the application using the command above
2. Paste your Groq API key in the sidebar (unless set via environment variable)
3. Upload your CSV or Excel file
4. Ask questions about your data in natural language, for example "What are the top 5 products by total revenue?"
5. View the answer shown in the app

## Notes

- Free-tier model names and rate limits change. If Groq reports the model doesn't exist, pick another from the [Groq models list](https://console.groq.com/docs/models) and enter it under **Model settings** (a model with good tool-calling support works best).
- If you see a `429` error, you've hit the free-tier rate limit; wait a minute and try again. Very large files make longer prompts, so they hit limits sooner.
- Don't commit your API key to GitHub; if you deploy to Streamlit Community Cloud, let each user paste their own key.
