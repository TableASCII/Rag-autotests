from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

import nbformat


class NotebookFunctionNotFoundError(LookupError):
    """Raised when the requested function is not present in the notebook."""


def load_function_from_notebook(
    notebook_path: str | Path,
    function_name: str,
    extra_globals: dict[str, Any] | None = None,
):
    """Load one function definition from a Jupyter notebook without executing the whole notebook.

    The original notebook initializes a model, creates a FAISS index, configures OpenRouter
    and launches Gradio at import/runtime. Tests should not do any of that.

    This helper parses only code cells, finds the requested ``def`` block and executes that
    function definition in a controlled namespace with fake dependencies supplied by tests.
    """
    path = Path(notebook_path)
    if not path.exists():
        raise FileNotFoundError(f"Notebook was not found: {path}")

    notebook = nbformat.read(path, as_version=4)
    namespace: dict[str, Any] = dict(extra_globals or {})

    for cell in notebook.cells:
        if cell.cell_type != "code":
            continue

        try:
            module = ast.parse(cell.source)
        except SyntaxError:
            continue

        for node in module.body:
            if isinstance(node, ast.FunctionDef) and node.name == function_name:
                function_module = ast.Module(body=[node], type_ignores=[])
                ast.fix_missing_locations(function_module)
                exec(compile(function_module, filename=str(path), mode="exec"), namespace)
                return namespace[function_name]

    raise NotebookFunctionNotFoundError(
        f"Function {function_name!r} was not found in {path.name}"
    )
