"""
Builds the Crew from the 4 agents and 4 tasks, runs it, and returns the results.
Only ONE function: run_research().
"""
import re
import threading

from crewai import Crew, Process

from agents import build_agents   # the 4 agents
from tasks import build_tasks     # the 4 tasks

# Agents in the order they work (the UI uses these names for the status lines)
AGENT_KEYS = ["research", "analysis", "factcheck", "writer"]

# Lock = only one research run at a time
_run_lock = threading.Lock()


def run_research(topic, on_status=None):
    """Run the 4-agent workflow and return a dictionary with the results.

    topic     : the research topic typed by the user
    on_status : optional function the UI gives us, called like
                on_status("research", "working").
                Statuses: waiting, working, completed, failed.
    """
    # 1) Check the topic
    topic = (topic or "").strip()
    if not topic:
        raise ValueError("Please enter a research topic.")

    # 2) Refuse to start if another run is already going
    if not _run_lock.acquire(blocking=False):
        raise RuntimeError("A research run is already in progress.")

    # If the UI gave no status function, use one that does nothing
    notify = on_status or (lambda key, status: None)
    current = {"agent": "research"}   # which agent is working right now

    try:
        for k in AGENT_KEYS:
            notify(k, "waiting")

        # 3) Create agents and tasks
        agents = build_agents()

        # Called by CrewAI when task number i REALLY finishes
        def make_cb(i):
            def cb(_output):
                notify(AGENT_KEYS[i], "completed")           # this agent is done
                if i + 1 < len(AGENT_KEYS):
                    current["agent"] = AGENT_KEYS[i + 1]
                    notify(AGENT_KEYS[i + 1], "working")     # next agent starts
            return cb

        tasks = build_tasks(agents, topic, [make_cb(i) for i in range(4)])

        # 4) The core CrewAI code
        crew = Crew(
            agents=list(agents.values()),   # the team
            tasks=tasks,                    # the jobs
            process=Process.sequential,     # one after another
            verbose=False,                  # True = print details in the terminal
        )

        # 5) Start the work
        notify("research", "working")
        result = crew.kickoff(inputs={"topic": topic})

        # 6) Collect results
        outs = [getattr(t, "raw", str(t)) for t in result.tasks_output]
        report = getattr(result, "raw", None) or str(result)

        # 7) Find the links in the References section of the report
        parts = re.split(r"(?im)^#{1,3}\s*references.*$", report, maxsplit=1)
        section = parts[1] if len(parts) > 1 else report
        sources, seen = [], set()
        for title, url in re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", section):
            if url not in seen:
                seen.add(url)
                sources.append({"title": title.strip(), "url": url})
        for url in re.findall(r"https?://[^\s<>)\]]+", section):
            url = url.rstrip(".,;")
            if url not in seen:
                seen.add(url)
                sources.append({"title": url, "url": url})

        return {
            "topic": topic,
            "report": report,
            "research": outs[0] if len(outs) > 0 else "",
            "analysis": outs[1] if len(outs) > 1 else "",
            "factcheck": outs[2] if len(outs) > 2 else "",
            "sources": sources,
        }

    except Exception as exc:  # noqa: BLE001
        # Mark the agent that was working as failed
        notify(current["agent"], "failed")

        # Turn common technical errors into clear messages
        low = str(exc).lower()
        if any(s in low for s in ("api key", "401", "403", "unauthorized", "permission")):
            raise RuntimeError("Authentication failed. Check your API keys in .env.") from exc
        if any(s in low for s in ("not found", "404", "decommissioned", "no longer supported")):
            raise RuntimeError("Model unavailable or retired. Update GEMINI_MODEL in .env.") from exc
        if any(s in low for s in ("rate limit", "429", "quota", "resource_exhausted")):
            raise RuntimeError("Rate limit or quota reached. Wait a minute and try again.") from exc
        if "timeout" in low or "timed out" in low:
            raise RuntimeError("The request timed out. Please try again.") from exc
        raise RuntimeError(f"Workflow failed: {str(exc)[:400]}") from exc

    finally:
        _run_lock.release()   # always unlock, even after an error