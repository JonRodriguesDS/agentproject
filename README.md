# agentproject

A modular Python CLI AI agent that uses the OpenAI SDK routed through [OpenRouter](https://openrouter.ai/) to iteratively reason over prompts, execute sandboxed local tools, and return a final answer.

Built as part of the Boot.dev curriculum.

## Features

- **Multi-step agent loop** — Runs up to `20` iterations (`MAX_ITERATIONS`), appending assistant messages, tool calls, and tool results to conversation history until the model produces a final response.
- **Sandboxed tool execution** — Routes tool calls through `call_function.py`, parsing JSON arguments and explicitly overwriting `working_directory` to `"./calculator"` so the model can only operate inside the target directory.
- **Verbose inspection** — Pass `--verbose` to log prompt/completion token counts, called function names, parsed arguments, and raw tool outputs.
- **Explicit error handling** — Raises clear errors for missing API keys or empty tool outputs, and prints an error to `stderr` before exiting with code `1` if the 20-iteration cap is reached without a final answer.

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (recommended) or `pip`
- An [OpenRouter](https://openrouter.ai/) API key

## Installation & Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/JonRodriguesDS/agentproject.git
   cd agentproject
   ```

2. Install dependencies:

   ```bash
   uv sync
   ```

   Or with `pip`:

   ```bash
   pip install openai python-dotenv
   ```

3. Create a `.env` file in the project root (excluded from Git by `.gitignore`):

   ```env
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   ```

## Usage

Run the agent with a prompt as a positional argument:

```bash
uv run main.py "Explain how the calculator project works"
```

Enable `--verbose` to inspect token usage and each tool call in the loop:

```bash
uv run main.py "Fix the bug in the calculator tests" --verbose
```

## Project Structure

```text
.
├── main.py             # CLI entry point (argparse), OpenRouter client, and 20-step agent loop
├── call_function.py    # Tool dispatcher, JSON argument parsing, and directory sandboxing
├── prompts.py          # System prompt definition
├── calculator/         # Sandboxed target directory for agent tools
└── .gitignore          # Excludes .env, .venv, and Python build/cache artifacts
```

## Security

- **Secrets protection:** `.env` is listed in `.gitignore`. Never commit your `OPENROUTER_API_KEY` to version control.
- **Directory sandboxing:** `call_function.py` always overrides any model-supplied `working_directory` argument with `"./calculator"` to prevent path escapes.

## Troubleshooting

- **Missing API key (`RuntimeError: API key not found`):** Verify that `.env` exists in the project root and contains `OPENROUTER_API_KEY=...` (or export it in your shell).
- **Missing usage metadata:** If OpenRouter returns an incomplete payload without `response.usage`, check your API key validity, rate limits, and network connection.
- **Max iterations reached (exit code `1`):** The model did not produce a final text response within 20 iterations. Re-run with `--verbose` to see which tool calls are repeating.
