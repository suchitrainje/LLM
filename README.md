# Prompt Routing Service

A simple service demonstrating the 'Classify then Respond' pattern for LLMs. This service intelligently routes user queries to distinct AI expert personas (e.g. Code, Data, Writing, Career) via a two-step LLM call process.

## Architecture & Design

The service implements Intent-Based Routing:
1. **Classify**: A fast, low-temperature prompt instructs the model to return a structured JSON response to determine the user's intent. The possible intents are: `code`, `data`, `writing`, `career`, `unclear`.
2. **Respond**: Based on the detected intent, the system retrieves a specialized system prompt from `prompts.json` and makes a second LLM API call to generate a contextually-aware answer.
3. **Handle Edge Cases**: If the user's intent is `unclear` or below a defined confidence threshold (0.7), the router asks for clarification rather than defaulting to a persona. Malformed classification responses are gracefully caught and defaulted to `unclear`.

## Setup Instructions

### Prerequisites
- Python 3.9+ or Docker
- An OpenAI API Key (`OPENAI_API_KEY`)

### Local Setup (Without Docker)

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up Environment Variables**:
   Copy `.env.example` to `.env` and add your actual `OPENAI_API_KEY`.
   ```bash
   cp .env.example .env
   # Edit .env and insert your API key
   ```

3. **Run the CLI Interactive Terminal**:
   ```bash
   python cli.py
   ```

4. **Run the Automated Tests**:
   ```bash
   python cli.py --test
   ```

### Docker Setup

1. **Set up Environment Variables**:
   Ensure `.env` contains your `OPENAI_API_KEY` or export it into your shell.

2. **Run Tests via Docker Compose**:
   ```bash
   docker-compose up --build
   ```
   This will spin up the container, execute `cli.py --test`, generate/append to `route_log.jsonl` in your local directory (mapped via volume), and exit.

3. **Run Interactive CLI via Docker**:
   ```bash
   docker run -it --env OPENAI_API_KEY=your_key_here prompt_router python cli.py
   ```

## Included Stretch Goals
- **Manual Override**: Prefix your prompt with an intent (e.g. `@code How do I sort?`) to force the service to use a specific persona and bypass the classification step.
- **Confidence Thresholding**: If the classifier's `confidence` score is below `0.7`, the service treats the intent as `unclear` and asks the user for clarification.
