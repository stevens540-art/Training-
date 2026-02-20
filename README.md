# PCSO Training Scenario Generator

A web application that generates realistic law enforcement training scenarios for **Pasco County Sheriff's Office** deputies, powered by the Claude AI API.

## Features

- Training corporals can provide as much or as little detail as they want
- Automatically fills in missing details (location, time, weather, etc.) with realistic Pasco County context
- 20+ scenario type options across traffic, criminal, crisis, and community categories
- Streaming output — see the scenario generate in real-time
- Copy to clipboard and print functionality
- Designed for all experience levels from FTO recruits to senior deputies

## Generated Scenario Sections

Every scenario includes:
- Dispatch/CAD call information
- Detailed scene description
- Step-by-step scenario narrative with decision points
- Key training objectives
- Applicable Florida statutes and PCSO policy
- Ideal deputy response guide
- Common mistakes to avoid
- Debrief discussion questions
- Role-player instructions

## Setup

### Requirements
- Python 3.9+
- An [Anthropic API key](https://console.anthropic.com/)

### Installation

```bash
# Clone the repo
git clone <repo-url>
cd Training-

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### Running

```bash
python app.py
```

Then open your browser to `http://localhost:5000`

## Usage

1. Select a scenario type (or leave blank for a random scenario)
2. Optionally fill in any details you want to specify
3. Click **Generate Training Scenario**
4. The scenario streams in real time
5. Use **Copy** or **Print** to save/share the scenario

All fields are optional — the AI will create a complete, realistic scenario even with no input.
