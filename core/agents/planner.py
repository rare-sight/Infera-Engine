from core.models import get_openrouter_llm, invoke_model


def plan_research(topic: str) -> list[str]:
    """Use a model to select focused, topic-specific research questions."""
    prompt = f"""Break this topic into 3 focused investigative research questions.
Cover recent developments, key actors and decisions, and evidence about outcomes or risks.
Return only the questions, one per line.

Topic: {topic}
"""
    llm = get_openrouter_llm()
    for output_limit in (700, 1400):
        response = invoke_model(llm, prompt, max_output_tokens=output_limit)
        content = response.content
        if isinstance(content, list):
            content = "".join(
                block.get("text", "") if isinstance(block, dict) else str(block)
                for block in content
            )
        questions = [
            line.strip().removeprefix("-").removeprefix("•").strip()
            for line in str(content).splitlines()
        ]
        questions = [question for question in questions if question]
        if questions:
            return questions[:3]

    finish_reason = response.response_metadata.get("finish_reason", "unknown")
    raise ValueError(
        f"Research planner returned no questions after retry (finish reason: {finish_reason})."
    )
