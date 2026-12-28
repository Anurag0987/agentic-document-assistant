# agentic-document-assistant

A minimal Python CLI for comparing answers from the same model with and without
business context. Uses only the OpenAI SDK and Python's standard library.

## Setup and run

Use Python 3.10 or newer. From this directory in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Read the key without displaying it or putting it in shell history.
$env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'OpenAI API key' -AsSecureString)).Password
$env:OPENAI_MODEL = Read-Host 'Responses API model ID available to your account'

# Run five built-in questions in both modes.
.\.venv\Scripts\python.exe chatbot.py --demo

# Or type your own questions; each is sent to both modes.
.\.venv\Scripts\python.exe chatbot.py
```

Type `exit` or `quit` to leave interactive mode. Both environment variables are
required; no key or model is hardcoded. These commands set them for the current
PowerShell session. The app reads environment variables directly and does not
load `.env` files. `.gitignore` excludes `.env` files and the virtual environment;
never paste a real key into source files or commit one.

## How it works

| Component | Purpose |
| --- | --- |
| `BASE_PROMPT` | Generic instructions shared by both modes. |
| `POLICIES` | Exactly five invented rules: accepted IDs, expiry, address evidence, name matching, and image quality. Edit these to change business context. |
| `MODES` | Defines the two prompts. Only the second includes the policies and guidance to apply them. |
| `QUESTIONS` | Five sample questions, one for each policy, used by `--demo`. |
| `compare()` | Sends each question twice using the same model and prints labeled answers. Uses `responses.create()` and reads `output_text`. Reports API failures without printing raw error details. |
| `main()` | Parses `--demo`, validates environment variables, creates the SDK client, and runs the demo or input loop. |
| `requirements.txt` | Declares the single third-party dependency: `openai`. |
| `.gitignore` | Keeps common local secret files and generated Python files out of Git. |

For example, the policy-aware mode should reject a driver's license under policy
1 and request a new cropped image under policy 5. The generic mode has no company
rules, so it may give general advice or ask which rules apply. Compare the actual
outputs; these are expected behaviors, not recorded model answers.

Each question makes two independent API requests, with no conversation history
or previous answers passed to either mode. The demo makes ten requests. API usage
is billed to your account. Answers can vary between runs; prompt context guides
the model but does not guarantee policy compliance.

The app sends text questions only. It does not inspect documents, retain chat
history, or perform actual verification. The five policies are fictional demo
rules. There are no frameworks, retrieval, databases, or frontend.

SDK reference: [Official OpenAI Python documentation](https://developers.openai.com/api/reference/python).
