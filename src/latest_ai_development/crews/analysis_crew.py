from crewai import Crew, Task
from agents.strategy_agent import get_strategy_agent
from crews.llm_factory import get_strong_llm
from tools.token_counter import estimate_tokens_for_model, track_token_usage


def run_analysis_crew(company: str, competitors_data: dict, customer_insights: dict = None):
    import json

    llm = get_strong_llm()
    agent = get_strategy_agent(llm)

    # Build a concise input using pre-computed summaries when available
    comp_summaries = []
    for comp in competitors_data:
        name = comp.get("competitor") or comp.get("name") or "unknown"
        summary = comp.get("summary") or ""
        # Explicitly include features and pricing so the analysis agent can reference them
        features = comp.get("features") or []
        pricing = comp.get("pricing") or "N/A"
        offerings = comp.get("offerings") or []

        comp_summaries.append(
            f"{name}: Features: {features}; Pricing: {pricing}; Offerings: {offerings}; Summary: {summary}"
        )

    ci_summaries = []
    if customer_insights:
        for name, ci in customer_insights.items():
            s = ci.get("summary") if isinstance(ci, dict) and "summary" in ci else ""
            top_features = []
            top_issues = []
            avg_sentiment = None
            # Try to access structured customer intelligence if available
            if isinstance(ci, dict) and "data" in ci and isinstance(ci["data"], dict):
                agent_data = ci["data"].get("Agent") if isinstance(ci["data"].get("Agent"), dict) else None
                if agent_data:
                    top_features = agent_data.get("top_features", [])
                    top_issues = agent_data.get("top_issues", [])
                    avg_sentiment = agent_data.get("avg_sentiment")
            else:
                # Try to parse summary string if structured
                try:
                    parsed = json.loads(s) if s else {}
                    agent_data = parsed.get("Agent") if isinstance(parsed, dict) else None
                    if agent_data:
                        top_features = agent_data.get("top_features", [])
                        top_issues = agent_data.get("top_issues", [])
                        avg_sentiment = agent_data.get("avg_sentiment")
                except Exception:
                    pass

            ci_summaries.append(
                f"{name}: top_features: {top_features}; top_issues: {top_issues}; avg_sentiment: {avg_sentiment}; summary: {s}"
            )

    task_desc = (
    f"You are analyzing ONLY {company} (smartphones and consumer electronics only).\n"
    "Focus your analysis on Samsung versus the following competitors: Apple, Xiaomi, OnePlus, Huawei, Google (Pixel).\n"
    "Ignore cloud, enterprise, ads, and software-only product lines — do NOT analyze those.\n\n"

    "Produce a concise, executive-level, comparative SWOT tailored to consumer electronics and smartphones.\n"
    "Each list must have at most 6 bullet points.\n\n"

    "Use the competitor summaries (including explicit features and pricing ranges) and customer intelligence below.\n"
    "Strengths and weaknesses MUST be derived from: customer 'top_features' and 'top_issues', competitor feature competitiveness, and pricing differences — reference them explicitly in your reasoning.\n"
    "IMPORTANT: All JSON string values MUST be single-line (no newline characters). Replace newlines with spaces. Keep list items concise (single short sentence) and ensure the output is complete and parsable (no trailing commas).\n\n"
    f"Competitor summaries (features + pricing):\n{chr(10).join(comp_summaries)}\n\n"
    f"Customer intelligence summaries (top_features, top_issues, avg_sentiment):\n{chr(10).join(ci_summaries)}\n\n"
    "Return ONLY a JSON object with the following exact shape (no extra keys, no markdown):\n"
    "{\n"
    "  \"positioning\": \"...\",\n"
    "  \"strengths\": [\"...\"],\n"
    "  \"weaknesses\": [\"...\"],\n"
    "  \"opportunities\": [\"...\"],\n"
    "  \"threats\": [\"...\"],\n"
    "  \"recommended_strategy\": {\n"
    "      \"pricing\": \"...\",\n"
    "      \"product\": \"...\",\n"
    "      \"technology\": \"...\",\n"
    "      \"market\": \"...\"\n"
    "  }\n"
    "}\n"
    "Each list (strengths/weaknesses/opportunities/threats) should be comparative when possible (e.g., 'vs Apple: ...') and cite the data point used (e.g., 'top_issue: Battery Life', 'pricing: $499-$999')."

    )

    # If the task description is still large, compress it further

    # If the task description is still large, compress it further
    SAFE_LIMIT = 3000  # tokens
    estimated = estimate_tokens_for_model(task_desc, llm.model)
    if estimated > SAFE_LIMIT:
        from tools.summarizer import summarize_text
        task_desc = summarize_text(task_desc, max_tokens=600)

    task = Task(
    description=task_desc,
    expected_output="""
    {
      "positioning": "string",
      "strengths": ["string"],
      "weaknesses": ["string"],
      "opportunities": ["string"],
      "threats": ["string"],
      "recommended_strategy": {
        "pricing": "string",
        "product": "string",
        "technology": "string",
        "market": "string"
      }
    }
    """,
    agent=agent
)



    crew = Crew(
        agents=[agent],
        tasks=[task],
        verbose=True
    )

    result = crew.kickoff()
    
    # Track token usage for analysis crew
    task_desc_for_tracking = task.description
    result_str = str(result) if result else ""
    
    input_tokens = estimate_tokens_for_model(task_desc_for_tracking, llm.model)
    output_tokens = estimate_tokens_for_model(result_str, llm.model)
    
    track_token_usage(f"Analysis ({llm.model})", input_tokens, output_tokens)
    
    return result

