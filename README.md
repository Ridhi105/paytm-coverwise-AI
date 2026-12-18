
# Paytm CoverWise AI

### Understand Your Insurance Before You Need It.

CoverWise AI is an AI-powered insurance understanding
platform designed to make complex insurance policy
documents easier for Indian households to understand.

## Core Concept

POLICY-TO-PEOPLE INTELLIGENCE

Users upload insurance policy documents and receive
simple-language explanations grounded in actual policy
wording and supporting page references.

## Current Features

- Premium Streamlit dashboard with coverage snapshots
- PDF upload and page-aware text extraction
- Policy topic detection for waiting periods, exclusions, room rent,
  maternity and pre-existing disease wording
- Evidence-grounded policy assistant using hybrid TF-IDF retrieval
- Supporting policy text and page references
- Family protection calculations with risk indicators and Plotly charts
- Two-policy comparison
- Downloadable CSV reports

## Technology Stack

- Python
- Streamlit
- PyMuPDF
- Pandas
- Plotly
- Scikit-learn

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd Paytm-CoverWise-AI
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Run the application from the project directory:

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run app.py
```

The Streamlit sidebar opens the dashboard and the existing multipage tools:
policy upload, policy intelligence, policy assistant, comparison, family
protection and reports.

Run the focused test suite:

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

## Project Status

The assistant uses deterministic, evidence-grounded retrieval.
It does not use an external generative AI model and does not infer
policy conditions that are absent from the uploaded document.

## Disclaimer

CoverWise AI is a demonstration platform.
It is not an insurer, insurance intermediary,
licensed insurance adviser or claims approval authority.

Users should verify important decisions against
their complete policy wording and official documents.
