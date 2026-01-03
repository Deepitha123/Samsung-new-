from crewai import Crew, Task
from agents.aggregator_agent import get_aggregator_agent
from crews.llm_factory import get_light_llm
from tools.token_counter import estimate_tokens_for_model, track_token_usage
import json


def run_aggregation_crew(all_data: dict):
    llm = get_light_llm()
    agent = get_aggregator_agent(llm)

    # Only send summaries to LLM, not full datasets
    company = all_data.get("company", "Unknown")
    strategy = all_data.get("strategy", {})

    competitors = [c["name"] for c in all_data.get("competitors", [])]

    task = Task(
        description=f"""
You are producing an executive business summary.

Company: {company}
Competitors: {competitors}
Strategy SWOT: {json.dumps(strategy)}

Return ONLY a JSON object:
{{
  "executive_summary": "string",
  "key_strengths": ["string"],
  "key_weaknesses": ["string"],
  "key_opportunities": ["string"],
  "key_threats": ["string"]
}}
""",
        expected_output="Valid JSON only",
        agent=agent,
    )

    crew = Crew(agents=[agent], tasks=[task], verbose=False)
    result = crew.kickoff()

    # Token tracking
    task_desc = task.description
    result_str = result.raw if hasattr(result, "raw") else str(result)

    input_tokens = estimate_tokens_for_model(task_desc, llm.model)
    output_tokens = estimate_tokens_for_model(result_str, llm.model)
    track_token_usage(f"Aggregation ({llm.model})", input_tokens, output_tokens)

    return result
