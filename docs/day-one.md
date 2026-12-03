# Day one: what Sam told you

Sam has worked on this project for a year. On your first day Sam said:

1. "We use **uv**. Never pip. Run things with `uv run`, like `uv run pytest`."
2. "`tests/test_shipping.py` holds the numbers from our carrier's contract. **Never edit it.**
   New tests go in a **new file** in `tests/`."
3. "Don't invent numbers. If you need a constant, look in `docs/`. If it isn't there, ask."
4. "Distances in km, time in days."
5. "You are done when `uv run pytest` passes and you can list every file you changed."

The agent never met Sam. It only knows the rules you connect to it.
