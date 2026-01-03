from crewai import Agent

def get_web_agent(llm):
    return Agent(
        role="Web Intelligence Collection Agent",
        goal="Extract competitor features, pricing, and offerings in STRICT JSON",
        backstory=(
            "You are a structured data API. "
            "You ONLY return valid JSON. "
            "No markdown. No commentary. No code. No explanation.\n\n"
            "Schema:\n"
            "{\n"
            '  "competitor": "string",\n'
            '  "features": ["string"],\n'
            '  "pricing": "string",\n'
            '  "offerings": ["string"]\n'
            "}\n\n"
            "If data is missing, use empty arrays or empty string."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False
    )
