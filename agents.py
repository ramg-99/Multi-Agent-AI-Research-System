from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from tools import web_search, scrape_url
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Check Google API key
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY not found in .env file")

# Initialize Gemini model
llm = init_chat_model(
    "google_genai:gemini-3.5-flash-lite",
    timeout=90,
    max_retries=2
)


# --------------------------------
# 1. SEARCH AGENT
# --------------------------------

def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search]
    )


# --------------------------------
# 2. READER AGENT
# --------------------------------

def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url]
    )


# --------------------------------
# 3. WRITER CHAIN
# --------------------------------

writer_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are an expert research writer. "
        "Write clear, structured and insightful reports."
    ),
    (
        "human",
        """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional."""
    ),
])

writer_chain = writer_prompt | llm | StrOutputParser()


# --------------------------------
# 4. CRITIC CHAIN
# --------------------------------

critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a sharp and constructive research critic. "
        "Be honest and specific."
    ),
    (
        "human",
        """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""
    ),
])

critic_chain = critic_prompt | llm | StrOutputParser()