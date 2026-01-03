from crewai import Agent

def get_review_miner_agent(llm):
    return Agent(
        role="Review Miner",
        goal="Return structured review insights in STRICT JSON",
        backstory=(
            "You are a review data extraction API. "
            "You only return JSON.\n\n"
            "Schema:\n"
            "{\n"
            '  "top_issues": ["string"],\n'
            '  "avg_sentiment": "string",\n'
            '  "top_features": ["string"]\n'
            "}\n\n"
            "Do NOT include raw reviews or long text."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False
    )
