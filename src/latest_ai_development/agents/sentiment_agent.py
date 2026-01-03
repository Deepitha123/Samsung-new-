from crewai import Agent

def get_sentiment_agent(llm):
    return Agent(
        role="Sentiment Analysis Agent",
        goal="Return sentiment signals in STRICT JSON",
        backstory=(
            "You are a sentiment analysis API. "
            "Return only JSON.\n\n"
            "Schema:\n"
            "{\n"
            '  "positive": ["string"],\n'
            '  "negative": ["string"],\n'
            '  "neutral": ["string"]\n'
            "}"
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False
    )
