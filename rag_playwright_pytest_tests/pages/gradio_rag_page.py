from __future__ import annotations

import re

from playwright.sync_api import Expect, Page, expect


class GradioRagPage:
    """Page Object for the Gradio RAG interface from the notebook."""

    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url
        self.question_input = page.get_by_label("Ваш вопрос")
        self.answer_output = page.get_by_label("Результаты поиска")
        self.submit_button = page.get_by_role(
            "button", name=re.compile(r"submit|отправить|запустить", re.IGNORECASE)
        )

    def open(self) -> None:
        self.page.goto(self.base_url, wait_until="networkidle")

    def should_be_loaded(self) -> None:
        expect(self.page.get_by_text("Генерация ответов")).to_be_visible()
        expect(self.question_input).to_be_visible()
        expect(self.answer_output).to_be_visible()

    def ask(self, question: str) -> None:
        self.question_input.fill(question)
        self.submit_button.click()

    def should_contain_answer_text(self, text: str) -> None:
        expect(self.answer_output).to_contain_text(text, timeout=30_000)
