from __future__ import annotations

import pytest

from tests.utils.notebook_loader import load_function_from_notebook


class FakeModel:
    def __init__(self) -> None:
        self.encoded_texts: list[list[str]] = []
        self.normalize_values: list[bool] = []

    def encode(self, texts: list[str], normalize_embeddings: bool):
        self.encoded_texts.append(texts)
        self.normalize_values.append(normalize_embeddings)
        return [[0.1, 0.2, 0.3]]


class FakeIndex:
    def __init__(self) -> None:
        self.search_calls: list[tuple[object, int]] = []

    def search(self, query_embedding, top_k: int):
        self.search_calls.append((query_embedding, top_k))
        # The notebook removes duplicated documents from the retrieved results.
        return [[0.99, 0.91, 0.88, 0.77, 0.66, 0.55]], [[0, 1, 2, 3, 4, 5]]


@pytest.mark.unit
def test_semantic_search_adds_e5_query_prefix_and_multiplies_top_k(notebook_path):
    model = FakeModel()
    index = FakeIndex()
    documents = [
        "Информация о ректоре",
        "Информация о приемной комиссии",
        "Информация о ректоре",  # duplicate paragraph
        "Информация о расписании",
        "Информация об общежитии",
        "Информация о стипендии",
    ]

    semantic_search = load_function_from_notebook(
        notebook_path,
        "semantic_search",
        extra_globals={"model": model, "index": index, "documents": documents},
    )

    results = semantic_search("Кто ректор политеха?", top_k=2)

    assert model.encoded_texts == [["query: Кто ректор политеха?"]]
    assert model.normalize_values == [True]
    assert index.search_calls[0][1] == 6
    assert results == [
        ("Информация о ректоре", 0.99),
        ("Информация о приемной комиссии", 0.91),
        ("Информация о расписании", 0.77),
        ("Информация об общежитии", 0.66),
        ("Информация о стипендии", 0.55),
    ]


@pytest.mark.unit
def test_semantic_search_returns_empty_list_when_index_has_no_matches(notebook_path):
    model = FakeModel()

    class EmptyIndex:
        def search(self, query_embedding, top_k: int):
            return [[]], [[]]

    semantic_search = load_function_from_notebook(
        notebook_path,
        "semantic_search",
        extra_globals={"model": model, "index": EmptyIndex(), "documents": []},
    )

    assert semantic_search("несуществующий вопрос") == []
