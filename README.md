
# AI Drone Security System

## Project Overview

An AI-powered drone security monitoring system that
analyses simulated drone observations and telemetry,
tracks vehicle movements, generates security alerts,
and answers natural-language questions using stored
monitoring records.

## Key Features

- Simulated drone monitoring
- AI-based object and activity extraction
- Vehicle entry and exit tracking
- Context-aware security alerts
- Loitering detection
- Fire and smoke detection from simulated descriptions
- Drone battery monitoring
- SQLite database for persistent storage
- Natural-language question answering
- AI-generated mission reports
- Gemini as the primary AI model
- Claude as an optional fallback model
- API request limits and response caching
- Streamlit dashboard

## Tech Stack

- Python
- LangChain
- Google Gemini
- Anthropic Claude
- SQLite
- Streamlit
- Pandas
- Python-dotenv

## System Architecture

Simulated Drone Data
        |
        v
AI Detection and Analysis
        |
        v
SQLite Database + Alert Engine
        |
        v
AI Agent and Streamlit Dashboard

## Project Structure

- app.py - Streamlit dashboard
- agent.py - Monitoring pipeline and AI reasoning
- detector.py - Object and activity extraction
- simulator.py - Simulated drone observations
- database.py - Database operations
- alert_engine.py - Context-aware alert generation
- llm_provider.py - AI provider and fallback management
- config.py - Project configuration
- requirements.txt - Python dependencies
- .env.example - Environment variable template

## Installation

Create a virtual environment:

    python -m venv venv

Activate the environment on Windows:

    venv\Scripts\activate

Install dependencies:

    pip install -r requirements.txt

Create a .env file using .env.example as a template.

Add your Google Gemini API key.
The Anthropic API key is optional.

## Run the Application

    streamlit run app.py

Open the application in your browser:

    http://localhost:8501

Run the monitoring simulation to populate the database
if no monitoring records are available.

## Example Results

The system was tested using 34 simulated drone frames.

| Metric | Result |
|---|---|
| Total frames | 34 |
| Successful analyses | 34 |
| Failed analyses | 0 |
| Object observations | 26 |
| Vehicle entry events | 4 |
| Total alerts | 6 |
| Critical alerts | 1 |

## Example AI Questions

- How many times did the blue Ford F150 enter the property?
- What security alerts were generated?
- Was any fire or smoke observed near the warehouse?
- What was the final battery reading?

## API Cost Management

The system reuses previously successful frame analyses
and caches identical AI prompts.

Gemini is the primary AI provider. Claude can be enabled
as an optional fallback with a configurable request limit.

API keys are stored in environment variables and are
excluded from version control.

## Limitations

- The system uses simulated descriptions and telemetry,
  not actual drone video footage.
- Successful frame processing does not represent
  real-world object detection accuracy.
- AI-generated responses may contain inaccuracies.
- Vehicle and person tracking uses descriptive attributes
  rather than verified unique identities.
- API availability depends on provider quotas.
- The Claude request limit is not a monetary spending cap.

## Future Improvements

- Real-time drone video integration
- Computer vision-based object detection
- Improved object tracking
- Real-time notifications
- Integration with drone management platforms

## Author

Sachin Kumar

B.Tech, Electrical Engineering

Delhi Technological University
