import os
from dotenv import load_dotenv
from openai import OpenAI
import argparse



load_dotenv()

api_key = os.environ.get("OPENROUTER_API_KEY")

if api_key is None:
    raise RuntimeError("API key not found. Please set it in your key.env file or environment variables.")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
)
parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
args = parser.parse_args()


response = client.chat.completions.create(
    model="openrouter/free",
    messages=[
        {
            "role": "user",
            "content": args.user_prompt,
        }
    ],
)

def main():
    if response.usage.prompt_tokens is None:
        raise RuntimeError("Missing usage metadata from OpenRouter response; the API request may have failed or returned an incomplete payload.")
    print(f"Prompt tokens: {response.usage.prompt_tokens}")
    print(f"Response tokens: {response.usage.completion_tokens}")
    print(f"Response: ") 
    print(f"Prompt: {args.user_prompt}")
    print(f"Response: {response.choices[0].message.content}")



if __name__ == "__main__":
    main()
