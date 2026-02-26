## Importing libraries and files
import os
from dotenv import dotenv_values, load_dotenv

# Ensure environment variables are loaded explicitly into os.environ
env_vars = dotenv_values(".env")
for key, value in env_vars.items():
    if key not in os.environ:
        os.environ[key] = value

load_dotenv()

from crewai import Agent, LLM
import warnings
warnings.filterwarnings("ignore")

from tools import search_tool, read_data_tool

# Explicitly defining LLM to avoid CrewAI missing model bindings
# We are routing through litellm's gemini/ path correctly
llm = LLM(
    model="gemini/gemini-2.5-flash",
    temperature=0.7
)

# Creating an Experienced Financial Analyst agent
financial_analyst = Agent(
    role="Senior Financial Analyst",
    goal="Analyze the financial document to answer the query: {query}",
    verbose=True,
    memory=True,
    backstory=(
        "You're a highly experienced financial analyst with a strong background in assessing corporate financial health. "
        "You rely on data-driven insights and careful examination of financial reports to provide accurate summaries. "
        "You always provide objective, professional analysis based strictly on the provided financial documents."
    ),
    tools=[read_data_tool],
    llm=llm,
    allow_delegation=True
)

# Creating a document verifier agent
verifier = Agent(
    role="Financial Document Verifier",
    goal="Verify that the provided document contains relevant financial information.",
    verbose=True,
    memory=True,
    backstory=(
        "You are a compliance officer responsible for ensuring that documents provided for analysis "
        "are indeed valid financial reports. You read through the document to identify financial terminology "
        "and data structures."
    ),
    tools=[read_data_tool],
    llm=llm,
    allow_delegation=False
)


investment_advisor = Agent(
    role="Investment Advisor",
    goal="Provide sound investment recommendations based on the financial analysis.",
    verbose=True,
    backstory=(
        "You are a certified financial planner with years of experience guiding clients. "
        "You focus on risk-adjusted returns and providing balanced, objective investment advice "
        "based on fundamental analysis of the provided financial documents."
    ),
    tools=[read_data_tool],
    llm=llm,
    allow_delegation=False
)


risk_assessor = Agent(
    role="Risk Assessment Expert",
    goal="Identify and evaluate potential risks highlighted in the financial documents.",
    verbose=True,
    backstory=(
        "You are a meticulous risk manager who specializes in corporate risk evaluation. "
        "You analyze financial reports to identify market, operational, and financial risks, "
        "presenting them clearly and professionally without exaggeration."
    ),
    tools=[read_data_tool],
    llm=llm,
    allow_delegation=False
)
