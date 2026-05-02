from __future__ import annotations

import argparse

import gradio as gr


def generate_answer(question: str) -> str:
    if not question.strip():
        return "Не удалось найти подходящую информацию"
    return f"Ответ: тестовый ответ на вопрос: {question}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, required=True)
    args = parser.parse_args()

    iface = gr.Interface(
        fn=generate_answer,
        inputs=gr.Textbox(label="Ваш вопрос", placeholder="Введите ваш вопрос здесь"),
        outputs=gr.Textbox(label="Результаты поиска", lines=10),
        title="Генерация ответов",
        description="Введите вопрос и получите релевантный ответ",
    )
    iface.launch(server_name="127.0.0.1", server_port=args.port, prevent_thread_lock=True)

    # Keep process alive while pytest uses the app.
    import time

    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
