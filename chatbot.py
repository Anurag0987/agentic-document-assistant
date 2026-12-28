"""Compare the same question with and without synthetic business policies."""

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import APIError, OpenAI


BASE_PROMPT = "You are a helpful assistant. Answer concisely."

POLICIES = """These are synthetic document verification policies for this demo:
1. Accepted identity documents: only a passport or national identity card.
2. Expiry: an identity document must be unexpired on the submission date.
3. Proof of address: only a utility bill or bank statement issued within
   90 days before the submission date is accepted.
4. Name matching: names must match across documents, ignoring letter case
   and extra whitespace. Other differences require manual review.
5. Image quality: all document edges and required fields must be visible
   and readable. Otherwise request a new image before verification.

Apply these policies when relevant and cite the policy number. Do not invent
additional company rules. If a decision needs missing facts, ask for them.
"""

MODES = (
    ("1. Without business context", BASE_PROMPT),
    ("2. With synthetic policies", BASE_PROMPT + "\n\n" + POLICIES),
)

QUESTIONS = (
    "Can I use a driver's license as my identity document?",
    "My passport expired yesterday. Can it be verified today?",
    "Can I use a bank statement issued 100 days before submission as proof of address?",
    "My passport says Maya Rao, but my bank statement says Maya Sharma. What happens?",
    "My document photo is readable, but one edge is cropped. Can it be verified?",
)


def compare(client, model, question):
    """Use identical inputs and model; change only the instructions."""
    print(f"\nQuestion: {question}")
    for label, instructions in MODES:
        print(f"\n--- {label} ---", flush=True)
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": instructions},
                    {"role": "user", "content": question},
                ],
            )
            print(response.choices[0].message.content or "[No text returned.]")
        except APIError as error:
            # Avoid printing request details or credentials from error messages.
            print(f"Request failed ({type(error).__name__}). Check credentials, "
                  "model access, connectivity, and quota.", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="compare five sample questions")
    args = parser.parse_args()

    load_dotenv(Path(__file__).with_name(".env"))
    token = os.environ.get("HF_TOKEN", "").strip()
    model = os.environ.get("LLM_MODEL", "").strip()
    if not token or not model:
        parser.error("Set HF_TOKEN and LLM_MODEL in .env or your environment first.")

    with OpenAI(
        base_url="https://router.huggingface.co/v1",
        api_key=token,
    ) as client:
        if args.demo:
            for question in QUESTIONS:
                compare(client, model, question)
            return

        print("Enter a question to compare both modes. Type 'exit' or 'quit' to stop.")
        while True:
            try:
                question = input("\nYou: ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if question.lower() in {"exit", "quit"}:
                break
            if question:
                compare(client, model, question)


if __name__ == "__main__":
    main()
