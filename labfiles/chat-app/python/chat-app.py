# chat-app.py
import os
import json
import sys
from dotenv import load_dotenv
import requests
from azure.core.credentials import AzureKeyCredential

def main():
    load_dotenv()

    project_endpoint = os.getenv("PROJECT_ENDPOINT")
    model_deployment = os.getenv("MODEL_DEPLOYMENT")
    api_key = os.getenv("PROJECT_API_KEY")

    if not project_endpoint or not model_deployment or not api_key:
        print("Error: PROJECT_ENDPOINT, MODEL_DEPLOYMENT and PROJECT_API_KEY must be set in .env")
        sys.exit(1)

    # make sure endpoint has no trailing slash
    project_endpoint = project_endpoint.rstrip("/")

    print("Enter your prompt (or type 'quit' to exit):")
    while True:
        prompt_text = input("> ").strip()
        if prompt_text.lower() == "quit":
            break
        if len(prompt_text) == 0:
            print("Please enter a prompt.")
            continue

        try:
            result = call_foundry_chat(project_endpoint, model_deployment, api_key, prompt_text)
            # result is the parsed JSON response
            # try to extract content (depends on API shape)
            # Foundry /openai/chat/completions typically returns choices[0].message.content
            assistant = None
            if isinstance(result, dict):
                choices = result.get("choices")
                if choices and len(choices) > 0:
                    msg = choices[0].get("message")
                    if isinstance(msg, dict):
                        assistant = msg.get("content")
                    else:
                        # fallback if message is a string or different shape
                        assistant = choices[0].get("text") or str(choices[0])
            print("\nAssistant:", assistant, "\n")
        except Exception as ex:
            print("ERROR:", ex)

def call_foundry_chat(project_endpoint, deployment, api_key, user_text, max_tokens=300):
    """
    Call the Azure Foundry / OpenAI-compatible Chat completions endpoint using the project endpoint + deployment.
    """
    # build URL like:
    # {project_endpoint}/openai/deployments/{deployment}/chat/completions?api-version=2024-10-21
    api_version = "2024-10-21"
    url = f"{project_endpoint}/openai/deployments/{deployment}/chat/completions?api-version={api_version}"

    headers = {
        "Content-Type": "application/json",
        "api-key": api_key
    }

    # Build request body as per Chat Completions (messages list)
    body = {
        "messages": [
            {"role": "system", "content": "You are a helpful AI assistant."},
            {"role": "user", "content": user_text}
        ],
        "max_tokens": max_tokens
    }

    resp = requests.post(url, headers=headers, json=body, timeout=30)
    if resp.status_code != 200:
        # include response text for debugging
        raise Exception(f"HTTP {resp.status_code} - {resp.text}")

    return resp.json()

if __name__ == "__main__":
    main()
