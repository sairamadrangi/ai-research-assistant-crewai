"""
agents.py
Defines the Gemini LLM factory and the four specialised CrewAI agents.
"""
import os

from crewai import Agent, LLM
from crewai_tools import SerperDevTool
from dotenv import load_dotenv

# Load API keys from the .env file into environment variables
load_dotenv()


class ConfigError(Exception):
    """Raised when an API key or setting is missing."""


def get_llm() -> LLM:
    """Create the Gemini LLM.

    The model name comes from .env so you can swap it without touching code
    if a model is retired. CrewAI uses LiteLLM, hence the 'gemini/<model>' format.
    """
    key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    if not key or "your_" in key:
        raise ConfigError("GEMINI_API_KEY is missing in .env")
    return LLM(model=f"gemini/{model}", api_key=key, temperature=0.2, timeout=180)


def get_search_tool() -> SerperDevTool:
    """Serper (Google Search) tool. It reads SERPER_API_KEY from the environment."""
    key = os.getenv("SERPER_API_KEY", "").strip()
    if not key or "your_" in key:
        raise ConfigError("SERPER_API_KEY is missing in .env")
    return SerperDevTool(n_results=8)


def build_agents() -> dict:
    """Return the four agents in a dict keyed by short names."""
    llm = get_llm()
    search = get_search_tool()

    # Agent 1: gathers raw information and sources from the web
    researcher = Agent(
        role="Senior Research Specialist",
        goal="Find accurate, relevant and recent information on the topic '{topic}' "
             "and list the sources (title + URL) it came from.",
        backstory="You are an experienced researcher who knows how to craft effective "
                  "search queries and pick credible sources such as academic, "
                  "government, news and industry publications.",
        tools=[search],
        llm=llm,
        allow_delegation=False,
        max_iter=8,
        verbose=False,
    )

    # Agent 2: turns the raw material into insights (no web access needed)
    analyst = Agent(
        role="Research Analyst",
        goal="Analyse the collected research, identify the key findings, compare "
             "different perspectives and extract meaningful insights.",
        backstory="You are a sharp analyst who spots patterns, trade-offs and "
                  "disagreements between sources and explains what really matters.",
        llm=llm,
        allow_delegation=False,
        max_iter=5,
        verbose=False,
    )

    # Agent 3: double-checks claims with fresh searches
    fact_checker = Agent(
        role="Fact-Checking Specialist",
        goal="Verify the most important claims using independent web searches and "
             "flag anything incorrect or unsupported.",
        backstory="You are a meticulous fact-checker. You never accept a claim "
                  "without evidence and you clearly say when something cannot be verified.",
        tools=[search],
        llm=llm,
        allow_delegation=False,
        max_iter=8,
        verbose=False,
    )

    # Agent 4: writes the final polished report
    writer = Agent(
        role="Professional Report Writer",
        goal="Write a clear, well-structured research report with references.",
        backstory="You are a skilled technical writer who turns verified findings "
                  "into professional reports. You only cite sources that were "
                  "actually found by the team and never invent URLs.",
        llm=llm,
        allow_delegation=False,
        max_iter=5,
        verbose=False,
    )

    return {
        "research": researcher,
        "analysis": analyst,
        "factcheck": fact_checker,
        "writer": writer,
    }