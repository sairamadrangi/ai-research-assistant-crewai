"""
tasks.py
Defines the four sequential tasks. Each later task receives the earlier
tasks' outputs through the `context` parameter.
"""
from datetime import date

from crewai import Task


def build_tasks(agents: dict, topic: str, callbacks: list) -> list:
    """Create the 4 tasks in execution order.

    callbacks: four functions, called by CrewAI when each task finishes
               (used by the UI for accurate status updates).
    """
    today = date.today().strftime("%B %d, %Y")

    # Task 1: web research
    research_task = Task(
        description=(
            f"Today's date is {today}. Research the topic: '{topic}'.\n"
            "Use the search tool several times with different queries to cover "
            "definitions, current state, key facts/statistics, recent developments "
            "and differing viewpoints.\n"
            "Pick 6-10 credible sources."
        ),
        expected_output=(
            "A list of 6-10 sources. For each: the source title, the full URL, and "
            "a 2-4 sentence summary of the key facts it provides. URLs must come "
            "from the search results only."
        ),
        agent=agents["research"],
        callback=callbacks[0],
    )

    # Task 2: analysis (uses research output)
    analysis_task = Task(
        description=(
            f"Analyse the research collected on '{topic}'.\n"
            "Identify the most important findings, compare different perspectives, "
            "note agreements and contradictions between sources, and extract key insights."
        ),
        expected_output=(
            "A structured analysis with: 5-8 key findings, a comparison of "
            "perspectives, notable trends or gaps, and key insights. Refer to "
            "sources by title."
        ),
        agent=agents["analysis"],
        context=[research_task],
        callback=callbacks[1],
    )

    # Task 3: fact-checking (uses research + analysis)
    factcheck_task = Task(
        description=(
            f"Fact-check the key claims about '{topic}' made in the research and analysis.\n"
            "Select the 5-8 most important claims (especially numbers, dates and "
            "strong statements). Verify each with NEW web searches that aim to find "
            "independent sources."
        ),
        expected_output=(
            "A list of claims. For each: the claim, a verdict (VERIFIED / PARTIALLY "
            "VERIFIED / UNSUPPORTED / INCORRECT), a short explanation, and the URL "
            "of the supporting source (if any)."
        ),
        agent=agents["factcheck"],
        context=[research_task, analysis_task],
        callback=callbacks[2],
    )

    # Task 4: final report (uses everything)
    writing_task = Task(
        description=(
            f"Write a professional research report on '{topic}' using the research, "
            "analysis and fact-check results. Exclude or clearly caveat claims that "
            "were UNSUPPORTED or INCORRECT.\n\n"
            "Format the report in Markdown using EXACTLY these section headings, in order:\n"
            "# <Report Title>\n"
            "## Introduction\n"
            "## Research Findings\n"
            "## Analysis\n"
            "## Fact-Checking Results\n"
            "## Conclusion\n"
            "## References\n\n"
            "Rules:\n"
            "- In References list every source as a Markdown link: "
            "- [Source title](https://full-url)\n"
            "- Only use URLs that appeared in the earlier task outputs. Never invent URLs.\n"
            "- Do not wrap the answer in a code block."
        ),
        expected_output=(
            "A complete Markdown research report with the seven required headings "
            "and a References section of clickable Markdown links."
        ),
        agent=agents["writer"],
        context=[research_task, analysis_task, factcheck_task],
        callback=callbacks[3],
    )

    return [research_task, analysis_task, factcheck_task, writing_task]