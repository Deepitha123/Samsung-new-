try:
    import latest_ai_development.agents.strategy_agent as sa
    import latest_ai_development.crews.analysis_crew as ac
    print('Imported strategy_agent and analysis_crew OK')
except Exception as e:
    print('Import failed:', repr(e))
    raise
