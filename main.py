import argparse
import os
import sys
from dotenv import load_dotenv
from openai import OpenAI
from call_function import available_functions, call_function
from prompts import system_prompt

load_dotenv()

MAX_ITERATIONS = 20


def main() -> None:
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError(
            "API key not found. Please set OPENROUTER_API_KEY in your .env file or environment variables."
        )

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]

    for _ in range(MAX_ITERATIONS):
        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=available_functions,
        )

        if response.usage is None or response.usage.prompt_tokens is None:
            raise RuntimeError(
                "Missing usage metadata from OpenRouter response; the API request may have failed or returned an incomplete payload."
            )
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage.prompt_tokens}")
            print(f"Response tokens: {response.usage.completion_tokens}")

        message = response.choices[0].message
        messages.append(
            {
                "role": message.role,
                "content": message.content,
                **(
                    {
                        "tool_calls": [
                            {
                                "id": tc.id,
                                "type": tc.type,
                                "function": {
                                    "name": tc.function.name,
                                    "arguments": tc.function.arguments,
                                },
                            }
                            for tc in message.tool_calls
                        ]
                    }
                    if message.tool_calls
                    else {}
                ),
            }
        )

        if message.tool_calls:
            for tool_call in message.tool_calls:
                result_message = call_function(tool_call, verbose=args.verbose)
                content = result_message.get("content")
                if not content:
                    raise RuntimeError(
                        f"Tool call '{tool_call.function.name}' (id={tool_call.id}) returned empty content."
                    )

                if args.verbose:
                    print(f"-> {content}")

                messages.append(result_message)
        else:
            print(message.content)
            break
    else:
        print(
            f"Error: Model did not produce a final response after {MAX_ITERATIONS} iterations.",
            file=sys.stderr,
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
