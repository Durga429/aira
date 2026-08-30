# Airflow Guardian

**AI-Powered Self-Healing Pipelines for Apache Airflow**

This repository contains a clean, understandable proof-of-concept demonstrating how an AI agent can investigate an Apache Airflow pipeline failure using MCP tools, decide on an appropriate recovery action, execute an approved action within policy guardrails, and maintain an audit trail.

Designed for the conference talk: *"From Broken DAGs to Self-Healing Pipelines: AI-Driven Orchestration with Airflow"*

## Architecture

* **Airflow**: Simulates DAG execution and failures.
* **Self-Healing Agent**: A Python module using Google GenAI (Gemini) as the reasoning engine.
* **MCP Server**: Provides the tools (logs, metrics, Airflow API wrappers) that the AI uses to investigate the issue.
* **Policy Guardrail**: A strict YAML configuration defining allowed autonomous actions and minimum confidence levels.
* **Dashboard**: A FastAPI backend and modern UI visualizing the AI's thought process, decisions, and the real-time timeline.

## Quickstart

### Prerequisites

* Docker and Docker Compose
* An API key for Google Gemini (Gemini 2.5 Flash used in demo)

### Setup

1. Copy `.env.example` to `.env` and insert your Gemini API Key:
   ```bash
   cp .env.example .env
   # Edit .env and set GEMINI_API_KEY
   ```

2. Start the environment:
   ```bash
   docker-compose up --build
   ```

3. Open the UI:
   * **Guardian Dashboard**: [http://localhost:8000](http://localhost:8000)
   * **Airflow UI**: [http://localhost:8080](http://localhost:8080) (user: `admin`, pass: `admin`)

### Running the Demo

1. In the Guardian Dashboard, select a failure scenario (e.g., `API Failure` or `Volume Spike`).
2. Click **Trigger Agent**.
3. Watch the live timeline as the agent investigates, diagnoses, and heals the pipeline.

## Demo Scenarios

* **API Failure**: Simulates a timeout failure. Agent will retrieve logs, diagnose the issue, and recommend `RETRY_TASK`.
* **Volume Spike**: Simulates an out-of-memory error due to unexpected data volume. Agent will inspect logs, check historical volume vs current volume via MCP tools, diagnose a volume spike, and recommend `SWITCH_TO_HIGH_VOLUME_PROFILE`.
