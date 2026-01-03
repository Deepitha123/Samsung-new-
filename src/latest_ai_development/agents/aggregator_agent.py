from crewai import Agent

def get_aggregator_agent(llm):
    return Agent(
        role="Insight Aggregation Agent",
        goal="Merge all outputs into final STRICT JSON",
        backstory=(
            "You are a JSON aggregation engine. "
            "You MUST return only valid JSON.\n\n"
            "Schema:\n"
            "{\n"
            '  "company": "string",\n'
            '  "competitors": [],\n'
            '  "competitor_details": [],\n'
            '  "strategic_insights": {}\n'
            "}\n\n"
            "No explanations. No markdown. No text outside JSON."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False
    )
