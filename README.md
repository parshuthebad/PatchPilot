# PatchPilot — AI-assisted code review

PatchPilot is a Streamlit application that sends a user-provided coding task and source snippet to a configured Nebius Token Factory model. It displays a structured review, proposed replacement code, test suggestions, and a unified diff.

> **Safety:** PatchPilot does not execute generated code or run the suggested tests. Model output may be incorrect or insecure. Review the patch and test it in an isolated environment before using it.

## Features

- Python, JavaScript, and other language examples.
- Configurable Nebius API endpoint and model.
- Findings and a complete proposed source replacement.
- Test ideas and suggested test command.
- Unified diff between the original and proposed source.
- Downloadable patch.
- Defensive JSON parsing for structured model responses.
- No generated code execution.

## Requirements

- Python 3.10+
- A Nebius Token Factory API key with access to the selected model.

## Run locally

```bash
git clone https://github.com/parshuthebad/PatchPilot.git
cd PatchPilot/patchpilot_source
python -m venv .venv
```

Activate the environment:

Windows PowerShell:
```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install and launch:
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Configure the model

Enter the key in the sidebar or set environment variables before starting Streamlit:

PowerShell:
```powershell
$env:NEBIUS_API_KEY = "your-key"
$env:NEBIUS_BASE_URL = "https://api.tokenfactory.nebius.com/v1"
$env:NEBIUS_MODEL = "nvidia/nemotron-3-super-120b-a12b"
streamlit run app.py
```

macOS/Linux:
```bash
export NEBIUS_API_KEY="your-key"
export NEBIUS_BASE_URL="https://api.tokenfactory.nebius.com/v1"
export NEBIUS_MODEL="nvidia/nemotron-3-super-120b-a12b"
streamlit run app.py
```

The model name and availability can change; use a model enabled for your account and check the provider's current documentation. Never commit API keys.

## How to use

1. Describe the intended behavior or bug.
2. Paste the source code or load a sample.
3. Choose the source language.
4. Click Analyze and prepare patch.
5. Review the findings, replacement code, test suggestions, and diff.
6. Download the patch and apply it manually after review.
7. Run your project's real tests in a sandbox.

## Project structure

```text
patchpilot_source/
  app.py
  requirements.txt
  README.md
  DEMO_SCRIPT.md
config.toml
LICENSE
```

## Limitations

- The app reviews only the code supplied in the text area; it does not inspect a complete repository or resolve dependencies automatically.
- Test cases and commands are model-generated suggestions, not verified results.
- Large code snippets may exceed the model's context limits.
- Never paste secrets, private keys, production credentials, or confidential source code into an external model unless your organization permits it.

## License

MIT. See [LICENSE](LICENSE).
