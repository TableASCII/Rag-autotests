from __future__ import annotations

from types import SimpleNamespace

import pytest

from tests.utils.notebook_loader import load_function_from_notebook


class FakeChatCompletions:
    def __init__(self, answer: str = "Финальный ответ LLM") -> None:
        self.answer = answer
        self.calls: list[dict] = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=self.answer))]
        )


class FakeClient:
    def __init__(self, completions: FakeChatCompletions) -> None:
        self.chat = SimpleNamespace(completions=completions)


@pytest.mark.unit
def test_generate_answer_builds_prompt_from_top_three_documents(notebook_path):
    completions = FakeChatCompletions(answer="Ректор указан в найденных материалах.")

    def fake_semantic_search(question: str, top_k: int):
        assert question == "Кто ректор политеха?"
        assert top_k == 4
        return [
            ("Документ 1: информация о ректоре", 0.95),
            ("Документ 2: контакты университета", 0.90),
            ("Документ 3: справочная информация", 0.85),
        ]

    generate_answer = load_function_from_notebook(
        notebook_path,
        "generate_answer",
        extra_globals={
            "semantic_search": fake_semantic_search,
            "client": FakeClient(completions),
            "openrouter_model": "test-model",
        },
    )

    result = generate_answer("Кто ректор политеха?")

    assert "Ответ: Ректор указан в найденных материалах." in result
    call = completions.calls[0]
    assert call["model"] == "test-model"

    prompt = call["messages"][0]["content"][0]["text"]
    assert "Кто ректор политеха?" in prompt
    assert "Документ 1: информация о ректоре" in prompt
    assert "Документ 2: контакты университета" in prompt
    assert "Документ 3: справочная информация" in prompt
    assert "без упоминания источников" in prompt


@pytest.mark.unit
def test_generate_answer_returns_message_when_retriever_found_nothing(notebook_path):
    generate_answer = load_function_from_notebook(
        notebook_path,
        "generate_answer",
        extra_globals={
            "semantic_search": lambda question, top_k: [],
            "client": FakeClient(FakeChatCompletions()),
            "openrouter_model": "test-model",
        },
    )

    assert generate_answer("вопрос без ответа") == "Не удалось найти подходящую информацию"


@pytest.mark.unit
@pytest.mark.xfail(reason="Current notebook assumes that semantic_search always returns at least 3 results.")
def test_generate_answer_handles_less_than_three_documents(notebook_path):
    """Regression test for a robustness issue in the notebook implementation.

    Expected future behavior: the answer generator should work even with 1-2 retrieved
    documents. Current behavior: IndexError while reading search_results[2].
    """

    generate_answer = load_function_from_notebook(
        notebook_path,
        "generate_answer",
        extra_globals={
            "semantic_search": lambda question, top_k: [("Единственный документ", 0.9)],
            "client": FakeClient(FakeChatCompletions()),
            "openrouter_model": "test-model",
        },
    )

    assert "Ответ:" in generate_answer("короткий вопрос")
