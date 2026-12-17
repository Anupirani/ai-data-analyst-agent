import os
import tempfile
import csv
import streamlit as st
import pandas as pd
from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.duckdb import DuckDbTools
from agno.tools.pandas import PandasTools

# ---------------------------------------------------------------------------
# Free-tier setup: the LLM is served by Groq (free API key, no credit card).
# Get a key at https://console.groq.com/keys
# ---------------------------------------------------------------------------
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"  # free-tier model on Groq with good tool calling

# Function to preprocess and save the uploaded file
def preprocess_and_save(file):
    try:
        name = file.name.lower()
        # Read the uploaded file into a DataFrame
        if name.endswith('.csv'):
            df = pd.read_csv(file, encoding='utf-8', na_values=['NA', 'N/A', 'missing'])
        elif name.endswith('.xlsx'):
            df = pd.read_excel(file, na_values=['NA', 'N/A', 'missing'])
        else:
            st.error("Unsupported file format. Please upload a CSV or Excel file.")
            return None, None, None

        # Parse dates and numeric columns
        for col in df.columns:
            if 'date' in str(col).lower():
                df[col] = pd.to_datetime(df[col], errors='coerce')
            elif df[col].dtype == 'object':
                try:
                    df[col] = pd.to_numeric(df[col])
                except (ValueError, TypeError):
                    # Keep as is if conversion fails
                    pass

        # Create a temporary file to save the preprocessed data
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as temp_file:
            temp_path = temp_file.name
            # Save the DataFrame to the temporary CSV file with quotes around string fields
            df.to_csv(temp_path, index=False, quoting=csv.QUOTE_ALL)

        return temp_path, df.columns.tolist(), df  # Return the DataFrame as well
    except Exception as e:
        st.error(f"Error processing file: {e}")
        return None, None, None

# Streamlit app
st.title("📊 Data Analyst Agent (free Groq API)")

# Sidebar for API key
with st.sidebar:
    st.header("API Key")
    groq_key = st.text_input(
        "Enter your Groq API key (free):",
        type="password",
        value=os.getenv("GROQ_API_KEY", ""),
    )
    if groq_key:
        st.session_state.groq_key = groq_key
        st.success("API key saved!")
    else:
        st.session_state.pop("groq_key", None)
        st.warning("Please enter your Groq API key to proceed.")

    with st.expander("Model settings"):
        groq_model = st.text_input("Groq model", value=DEFAULT_GROQ_MODEL)
        st.caption("Free-tier model names change over time. If a model is retired, "
                   "paste a current one from console.groq.com/docs/models.")

# File upload widget
uploaded_file = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx"])

if uploaded_file is not None and "groq_key" in st.session_state:
    # Preprocess and save the uploaded file
    temp_path, columns, df = preprocess_and_save(uploaded_file)

    if temp_path and columns and df is not None:
        # Display the uploaded data as a table
        st.write("Uploaded Data:")
        st.dataframe(df)  # Use st.dataframe for an interactive table

        # Display the columns of the uploaded data
        st.write("Uploaded columns:", columns)

        # Initialize DuckDbTools
        duckdb_tools = DuckDbTools()

        # Load the CSV file into DuckDB as a table
        duckdb_tools.load_local_csv_to_table(
            path=temp_path,
            table="uploaded_data",
        )

        # Initialize the Agent with DuckDB and Pandas tools
        data_analyst_agent = Agent(
            model=Groq(id=groq_model, api_key=st.session_state.groq_key),
            tools=[duckdb_tools, PandasTools()],
            system_message="You are an expert data analyst. Use the 'uploaded_data' table to answer user queries. Generate SQL queries using DuckDB tools to solve the user's query. Provide clear and concise answers with the results.",
            markdown=True,
        )

        # Initialize code storage in session state
        if "generated_code" not in st.session_state:
            st.session_state.generated_code = None

        # Main query input widget
        user_query = st.text_area("Ask a query about the data:")

        # Add info message about terminal output
        st.info("💡 Check your terminal for a clearer output of the agent's response")

        if st.button("Submit Query"):
            if user_query.strip() == "":
                st.warning("Please enter a query.")
            else:
                try:
                    # Show loading spinner while processing
                    with st.spinner('Processing your query...'):
                        # Get the response from the agent
                        response = data_analyst_agent.run(user_query)

                        # Extract the content from the response object
                        if hasattr(response, 'content'):
                            response_content = response.content
                        else:
                            response_content = str(response)

                    # Display the response in Streamlit
                    st.markdown(response_content)

                except Exception as e:
                    st.error(f"Error generating response from the agent: {e}")
                    st.error("Please try rephrasing your query, check if the data format is correct, "
                             "or wait a minute if you hit the free-tier rate limit (429 error).")
