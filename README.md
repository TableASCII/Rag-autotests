# Тестовый проект для RAG-системы

Стек: **Pytest + Playwright**.

Проект покрывает два уровня RAG-ноутбука:

1. **Unit-тесты** для `semantic_search` и `generate_answer`.
   - Не запускают настоящую модель `SentenceTransformer`.
   - Не создают FAISS-индекс.
   - Не отправляют запросы в OpenRouter/LLM.
   - Используют mock/fake-объекты, чтобы проверять только логику проекта.

2. **UI-тесты** для Gradio-интерфейса.
   - Проверяют наличие заголовка, поля вопроса, поля ответа и кнопки запуска.
   - Проверяют пользовательский сценарий: ввести вопрос → отправить → получить ответ.
   - Могут работать как с настоящим запущенным Gradio-приложением, так и с тестовой fake-версией интерфейса.

## Структура

```text
rag_playwright_pytest_tests/
├── pages/
│   └── gradio_rag_page.py          # Page Object для Gradio UI
├── scripts/
│   └── copy_notebook_here.py        # Утилита для копирования исходного ноутбука
├── tests/
│   ├── conftest.py                  # Общие pytest fixtures
│   ├── support/
│   │   └── fake_gradio_app.py       # Легковесный Gradio app для UI smoke-тестов
│   ├── unit/
│   │   ├── test_generate_answer.py  # Тесты генерации ответа
│   │   └── test_semantic_search.py  # Тесты семантического поиска
│   ├── ui/
│   │   └── test_gradio_rag_ui.py    # Playwright UI-тесты
│   └── utils/
│       └── notebook_loader.py       # Загрузка функций из ipynb без запуска всего ноутбука
├── pytest.ini
├── requirements.txt
├── .env.example
└── rag-system.ipynb                 # Исходный ноутбук под тестами
```

## Установка

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

pip install -r requirements.txt
python -m playwright install chromium
```

## Запуск всех тестов

```bash
pytest
```

## Запуск только unit-тестов

```bash
pytest -m unit
```

## Запуск только UI-тестов

```bash
pytest -m ui
```

## Запуск UI-тестов против настоящего Gradio-приложения

Сначала запустите RAG-приложение из ноутбука или из экспортированного `.py`-файла. Например, если Gradio поднялся на `http://127.0.0.1:7860`:

```bash
pytest -m ui --rag-base-url=http://127.0.0.1:7860
```

Если `--rag-base-url` не указан, тесты автоматически поднимут `tests/support/fake_gradio_app.py`. Это удобно для проверки самих UI-тестов и Page Object без настоящей модели и LLM.

## Как подключить другой ноутбук

Вариант 1 — положить файл в корень проекта под именем `rag-system.ipynb`.

Вариант 2 — передать путь явно:

```bash
pytest -m unit --notebook-path=/path/to/rag-system.ipynb
```

Вариант 3 — скопировать через скрипт:

```bash
python scripts/copy_notebook_here.py /path/to/rag-system.ipynb
```

## Что именно проверяется

### `semantic_search`

- к пользовательскому запросу добавляется E5-префикс `query: `;
- embeddings строятся с `normalize_embeddings=True`;
- `top_k` умножается на 3, как в ноутбуке;
- дубликаты документов удаляются;
- расстояния/score возвращаются как `float`;
- пустой результат поиска корректно превращается в пустой список.

### `generate_answer`

- вызывается `semantic_search(question, top_k=4)`;
- в prompt попадают вопрос пользователя и три наиболее релевантных документа;
- используется указанная модель OpenRouter;
- ответ LLM возвращается в формате с префиксом `Ответ:`;
- если retriever ничего не нашел, возвращается сообщение `Не удалось найти подходящую информацию`.

В проекте также есть `xfail`-тест, который фиксирует потенциальную проблему текущего ноутбука: `generate_answer` предполагает, что `semantic_search` всегда вернет минимум 3 документа. Если документов меньше, текущая реализация может упасть с `IndexError`. Это хороший пример найденного дефекта для отчета по тестированию.

## Рекомендация по улучшению RAG-кода

Чтобы проект было проще тестировать и поддерживать, лучше вынести код из ноутбука в обычные Python-модули:

```text
rag_app/
├── config.py
├── retriever.py
├── generator.py
└── ui.py
```

Тогда тестам не придется извлекать функции из `.ipynb`, а зависимости вроде модели, индекса и LLM-клиента можно будет передавать явно через параметры или классы.
