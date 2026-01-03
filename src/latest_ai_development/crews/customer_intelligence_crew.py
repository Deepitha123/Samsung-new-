from crewai import Crew, Task
from crews.llm_factory import get_light_llm
from agents.review_miner_agent import get_review_miner_agent
from agents.churn_detector_agent import get_churn_detector_agent
from agents.feature_gap_miner_agent import get_feature_gap_miner_agent
from agents.sentiment_agent import get_sentiment_agent
from tools.token_counter import estimate_tokens_for_model, track_token_usage

import logging
import os
import json

# Setup file-based logger for customer intelligence
base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
logs_dir = os.path.join(base_dir, "logs")
os.makedirs(logs_dir, exist_ok=True)
log_path = os.path.join(logs_dir, "customer_intelligence.log")

logger = logging.getLogger("customer_intelligence")
logger.setLevel(logging.INFO)
if not logger.handlers:
    fh = logging.FileHandler(log_path)
    fh.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

def run_customer_intelligence_crew(competitor_name: str, sources: list):
    llm = get_light_llm()
    agents = [
        get_review_miner_agent(llm),
        get_churn_detector_agent(llm),
        get_feature_gap_miner_agent(llm),
        get_sentiment_agent(llm),
    ]

    tasks = []
    for agent in agents:
        tasks.append(Task(
            description=(
                f"Collect and return a SHORT JSON summary for {competitor_name} from sources {sources}. "
                "Return only JSON with keys: top_issues, avg_sentiment, top_features. "
                "Keep the output concise (max ~200 words). Do NOT include raw reviews or long text."
            ),
            expected_output="JSON object with keys: top_issues, avg_sentiment, top_features (concise).",
            agent=agent
        ))

    # If combined task descriptions are too large, replace with a short fixed prompt to save tokens
    DESC_SAFE_LIMIT = 1500
    combined_desc = " + ".join([t.description for t in tasks])
    if estimate_tokens_for_model(combined_desc, llm.model) > DESC_SAFE_LIMIT:
        short_desc = (
            f"Collect a very short JSON summary for {competitor_name}. "
            "Return keys: top_issues, avg_sentiment, top_features. Max 150 words."
        )
        for t in tasks:
            t.description = short_desc

    # Execute each task separately so we can log per-agent progress and handle retries
    results = {}

    logger.info(f"Starting Customer Intelligence for {competitor_name} with sources: {sources}")

    for t in tasks:
        agent_name = t.agent.__class__.__name__ if hasattr(t.agent, '__class__') else str(t.agent)
        logger.info(f"Agent {agent_name} starting task")

        desc_tokens = estimate_tokens_for_model(t.description, llm.model)
        logger.info(f"  Estimated description tokens: {desc_tokens}")

        crew = Crew(agents=[t.agent], tasks=[t], verbose=False)
        try:
            res = crew.kickoff()
            res_str = str(res) if res else ""
            out_tokens = estimate_tokens_for_model(res_str, llm.model)

            logger.info(f"  Agent {agent_name} completed. Estimated output tokens: {out_tokens}")
            track_token_usage(f"CustomerIntelligence:{agent_name} ({llm.model})", desc_tokens, out_tokens)

            results[agent_name] = res
        except Exception as e:
            err_str = str(e)
            logger.error(f"  Agent {agent_name} failed: {err_str}")
            # Retry with a much shorter prompt for size errors
            if "Request too large" in err_str or "tokens" in err_str or "413" in err_str:
                logger.info("  Retrying with shorter prompt for agent {agent_name}")
                short_desc = (
                    f"Collect a very short JSON summary for {competitor_name}. "
                    "Return keys: top_issues, avg_sentiment, top_features. Max 100 words."
                )
                t.description = short_desc
                desc_tokens = estimate_tokens_for_model(t.description, llm.model)
                res = crew.kickoff()
                res_str = str(res) if res else ""
                out_tokens = estimate_tokens_for_model(res_str, llm.model)

                logger.info(f"  Agent {agent_name} completed after retry. Estimated output tokens: {out_tokens}")
                track_token_usage(f"CustomerIntelligence:{agent_name} ({llm.model})", desc_tokens, out_tokens)
                results[agent_name] = res
            else:
                raise

    # Track combined token usage and return results mapping
    combined_desc = " + ".join([t.description for t in tasks])
    res_str = str(results) if results else ""
    track_token_usage(f"CustomerIntelligence ({llm.model})", estimate_tokens_for_model(combined_desc, llm.model), estimate_tokens_for_model(res_str, llm.model))

    logger.info(f"Completed Customer Intelligence for {competitor_name}. Agents run: {list(results.keys())}")

    return results