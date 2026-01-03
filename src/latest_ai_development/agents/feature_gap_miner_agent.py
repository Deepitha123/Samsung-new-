from crewai import Agent

def get_feature_gap_miner_agent(llm):
    return Agent(
        role="Feature Gap Miner",
        goal="Return requested or missing features in STRICT JSON",
        backstory=(
            "You are a product gap analysis API. "
            "Return only JSON.\n\n"
            "Schema:\n"
            "{\n"
            '  "requested_features": [\n'
            '    {\n'
            '      "feature": "string",\n'
            '      "count": number,\n'
            '      "examples": ["string"]\n'
            '    }\n'
            "  ]\n"
            "}"
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False
    )
