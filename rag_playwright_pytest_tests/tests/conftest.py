from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Iterator

import pytest
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_NOTEBOOK_PATH = PROJECT_ROOT / "rag-system.ipynb"


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--notebook-path",
        action="store",
        default=os.getenv("RAG_NOTEBOOK_PATH", str(DEFAULT_NOTEBOOK_PATH)),
        help="Path to the original RAG Jupyter notebook.",
    )
    parser.addoption(
        "--rag-base-url",
        action="store",
        default=os.getenv("RAG_BASE_URL", ""),
        help="URL of a running Gradio RAG app. If omitted, a fake app is started for UI smoke tests.",
    )


@pytest.fixture(scope="session")
def notebook_path(pytestconfig: pytest.Config) -> Path:
    path = Path(pytestconfig.getoption("--notebook-path")).expanduser().resolve()
    if not path.exists():
        pytest.skip(
            f"Notebook not found: {path}. Set RAG_NOTEBOOK_PATH or pass --notebook-path."
        )
    return path


def _get_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_until_ready(url: str, timeout_seconds: float = 30.0) -> None:
    deadline = time.time() + timeout_seconds
    last_error: Exception | None = None

    while time.time() < deadline:
        try:
            response = requests.get(url, timeout=1)
            if response.status_code < 500:
                return
        except requests.RequestException as error:
            last_error = error
        time.sleep(0.5)

    raise RuntimeError(f"Gradio app did not start at {url}. Last error: {last_error}")


@pytest.fixture(scope="session")
def rag_base_url(pytestconfig: pytest.Config) -> Iterator[str]:
    configured_url = pytestconfig.getoption("--rag-base-url")
    if configured_url:
        yield configured_url.rstrip("/")
        return

    port = _get_free_port()
    url = f"http://127.0.0.1:{port}"
    app_path = Path(__file__).parent / "support" / "fake_gradio_app.py"

    process = subprocess.Popen(
        [sys.executable, str(app_path), "--port", str(port)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )

    try:
        _wait_until_ready(url)
        yield url
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
