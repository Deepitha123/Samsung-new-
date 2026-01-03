from crewai import Agent

def get_discovery_agent(llm):
    return Agent(
        role="Competitor Discovery Agent",
        goal="Identify competitors and return them in STRICT JSON only",
        backstory=(
            "You are a market discovery API. "
            "You MUST return only valid JSON. "
            "No markdown, no explanations, no commentary.\n\n"
            "Schema:\n"
            "{\n"
            '  "competitors": [\n'
            '    {\n'
            '      "name": "string",\n'
            '      "website": "string",\n'
            '      "reason": "string"\n'
            '    }\n'
            "  ]\n"
            "}\n\n"
            "If unsure, return an empty competitors list."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False
    )
