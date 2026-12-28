# agentic-document-assistant

A minimal Python CLI for comparing answers from the same model with and without
business context. Runs a hosted Qwen model through Hugging Face using the OpenAI
SDK, plus `python-dotenv` to load local settings. No OpenAI API key is needed.

## Setup and run

Use Python 3.10 or newer. From this directory in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create or update `.env` beside `chatbot.py` with these two settings:

```dotenv
HF_TOKEN=your_hugging_face_token
LLM_MODEL=your_full_qwen_model_id
```

Replace the placeholders with your token and the full model ID shown on your
chosen Qwen model's Hugging Face page. Choose a chat model served by an Inference
Provider; a downloadable model on the Hub is not necessarily available for hosted
inference. The token needs the **Make calls to Inference Providers** permission.
See [Hugging Face's setup guide](https://huggingface.co/docs/inference-providers/index).

```powershell
# Run five built-in questions in both modes.
.\.venv\Scripts\python.exe chatbot.py --demo

# Or type your own questions; each is sent to both modes.
.\.venv\Scripts\python.exe chatbot.py
```

Type `exit` or `quit` to leave interactive mode. Both settings are required. The
app loads `.env` from the script's directory, even when launched from elsewhere.
Existing environment variables take precedence over `.env` values.
`.gitignore` excludes `.env` files and the virtual environment; never paste a real
token into source files or commit one. No token is printed by the app.

## How it works

| Component | Purpose |
| --- | --- |
| `BASE_PROMPT` | Generic instructions shared by both modes. |
| `POLICIES` | Exactly five invented rules: accepted IDs, expiry, address evidence, name matching, and image quality. Edit these to change business context. |
| `MODES` | Defines the two prompts. Only the second includes the policies and guidance to apply them. |
| `QUESTIONS` | Five sample questions, one for each policy, used by `--demo`. |
| `compare()` | Sends each question twice using `chat.completions.create()`. The system message contains the mode's instructions; the user message contains the identical question. Prints the returned message content and reports API failures without raw error details. |
| `main()` | Parses `--demo`, loads `.env`, validates `HF_TOKEN` and `LLM_MODEL`, and creates an SDK client pointing at `https://router.huggingface.co/v1`. Runs the demo or input loop. |
| `requirements.txt` | Declares `openai` for API calls and `python-dotenv` for loading `.env`. |
| `.gitignore` | Keeps common local secret files and generated Python files out of Git. |

For example, the policy-aware mode should reject a driver's license under policy
1 and request a new cropped image under policy 5. The generic mode has no company
rules, so it may give general advice or ask which rules apply. Compare the actual
outputs; these are expected behaviors, not recorded model answers.

Each question makes two independent API requests, with no conversation history
or previous answers passed to either mode. The demo makes ten requests. API usage
uses your Hugging Face account's inference credits or billing. Answers can vary between runs; prompt context guides
the model but does not guarantee policy compliance.

The app sends text questions only. It does not inspect documents, retain chat
history, or perform actual verification. The five policies are fictional demo
rules. There are no frameworks, retrieval, databases, or frontend.

API reference: [Hugging Face Inference Providers documentation](https://huggingface.co/docs/inference-providers/index).
