# PeoplePilot AI

An AI-powered HR policy and employee support assistant.

## Overview

PeoplePilot AI helps employees find answers to HR policy questions
and submit support tickets through an interactive Streamlit application.

## Features

- HR policy question answering using retrieved HR documents
- Context-aware conversational interactions
- Out-of-scope question handling
- Employee support ticket creation and tracking
- HR ticket escalation
- Escalation tracking
- SQLite database persistence

## Technology Stack

- Python
- Streamlit
- Large Language Models (Groq)
- Sentence Transformers
- Scikit-learn
- NumPy
- PyMuPDF
- SQLite

## Project Structure

text
PeoplePilot_AI/
├── app.py
├── search_engine.py
├── PeoplePilot_AI.ipynb
├── requirements.txt
├── documents/
├── outputs/
└── tools/
    └── ticket_manager.py


## Installation

1. Clone this repository.
2. Install dependencies:

   pip install -r requirements.txt

3. Create a .env file and configure your Groq API key.
4. Run the application:

   streamlit run app.py

## Security

API keys, private HR documents, databases and generated
embeddings are excluded from the public repository.

## Project Status

Core application features and ticket workflows have been tested.
Further evaluation, deployment and production hardening are planned.
