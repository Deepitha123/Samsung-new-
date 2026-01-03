from crewai import Agent

def get_churn_detector_agent(llm):
    return Agent(
        role="Churn Detector",
        goal="Extract churn reasons in STRICT JSON format",
        backstory=(
            "You are a churn analytics API. "
            "Return ONLY JSON.\n\n"
            "Schema:\n"
            "{\n"
            '  "churn_reasons": [\n'
            '    {\n'
            '      "reason": "string",\n'
            '      "count": number,\n'
            '      "examples": ["string"]\n'
            '    }\n'
            "  ]\n"
            "}\n\n"
            "If none found, return an empty list."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False
    )
