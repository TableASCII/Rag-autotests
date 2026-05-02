from __future__ import annotations

import pytest
from playwright.sync_api import Page, expect

from pages.gradio_rag_page import GradioRagPage


@pytest.mark.ui
@pytest.mark.smoke
def test_gradio_page_has_expected_controls(page: Page, rag_base_url: str):
    rag_page = GradioRagPage(page, rag_base_url)

    rag_page.open()

    rag_page.should_be_loaded()
    expect(page.get_by_text("Введите вопрос и получите релевантный ответ")).to_be_visible()


@pytest.mark.ui
@pytest.mark.smoke
def test_user_can_ask_question_and_see_answer(page: Page, rag_base_url: str):
    rag_page = GradioRagPage(page, rag_base_url)

    rag_page.open()
    rag_page.ask("Кто ректор политеха?")

    rag_page.should_contain_answer_text("Ответ:")
