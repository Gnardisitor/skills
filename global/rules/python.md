---
paths:
  - "**/*.py"
  - "**/pyproject.toml"
---

# Python

- Use `uv` for everything: `uv add`, `uv run`, `uv sync`. Never bare `pip`. Standalone scripts declare dependencies inline and run with `uv run --script`.
- Type every function signature, and keep strict mypy passing where the project uses it.
- New projects use ruff, strict mypy, and pytest.
