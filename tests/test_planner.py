from types import SimpleNamespace

from core.agents import planner


def test_planner_retries_empty_response_with_larger_output_limit(monkeypatch) -> None:
    monkeypatch.setattr(planner, "get_openrouter_llm", lambda: object())
    responses = iter(
        [
            SimpleNamespace(content="", response_metadata={"finish_reason": "length"}),
            SimpleNamespace(
                content="- First question?\n- Second question?",
                response_metadata={"finish_reason": "stop"},
            ),
        ]
    )
    output_limits = []

    def invoke_model(llm, prompt: str, max_output_tokens: int):
        output_limits.append(max_output_tokens)
        return next(responses)

    monkeypatch.setattr(planner, "invoke_model", invoke_model)

    questions = planner.plan_research("Example topic")

    assert questions == ["First question?", "Second question?"]
    assert output_limits == [700, 1400]
