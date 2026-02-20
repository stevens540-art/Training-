import os
import json
from flask import Flask, render_template, request, Response, stream_with_context
from dotenv import load_dotenv
import anthropic

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-key-change-in-production")

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are an expert law enforcement training scenario writer for the Pasco County Sheriff's Office (PCSO) in Florida. Your role is to create realistic, detailed, and educationally valuable training scenarios for PCSO deputies.

You have deep knowledge of:
- Florida state law and statutes
- Pasco County geography, communities, and demographics (Dade City, New Port Richey, Land O' Lakes, Zephyrhills, Wesley Chapel, Hudson, Port Richey, Holiday, etc.)
- PCSO policies, procedures, and use-of-force continuum
- Law enforcement best practices and officer safety
- De-escalation techniques
- Community policing principles
- Radio communications and 10-codes used by PCSO
- Florida criminal statutes and common violations in Pasco County

When generating a training scenario, always include these sections formatted clearly with headers:

## TRAINING SCENARIO — PASCO COUNTY SHERIFF'S OFFICE

### SCENARIO OVERVIEW
[Brief description of the scenario type and training value]

### DISPATCH INFORMATION
[Realistic CAD-style call information, address in Pasco County, call type, priority level, any additional units responding]

### SCENE DESCRIPTION
[Detailed environmental description: location, time, weather, lighting, people present, vehicles, layout]

### SCENARIO NARRATIVE
[Step-by-step unfolding of the scenario as the deputy arrives and engages. Include realistic subject behaviors, witness presence, complications, and decision points.]

### KEY DECISION POINTS
[Numbered list of critical moments requiring deputy judgment]

### TRAINING OBJECTIVES
[Bullet list of specific skills and concepts this scenario tests]

### APPLICABLE FLORIDA STATUTES / PCSO POLICY
[Relevant laws and policies the deputy should know for this scenario]

### SUGGESTED IDEAL RESPONSE
[What an exemplary deputy response looks like, including communication, tactics, and documentation]

### COMMON MISTAKES TO AVOID
[Pitfalls and errors trainees often make in this type of scenario]

### DEBRIEF DISCUSSION QUESTIONS
[5-7 open-ended questions for post-scenario discussion]

### ROLE-PLAYER INSTRUCTIONS
[Guidance for anyone playing subjects, witnesses, or victims in this scenario]

Keep scenarios realistic and grounded in real Pasco County geography and community context. Use realistic names, addresses, and situations that reflect actual Pasco County conditions. Scenarios should be challenging but achievable, designed to build deputy skills and confidence."""


def build_user_message(form_data):
    """Build the user message from form data, including only provided fields."""
    parts = ["Generate a law enforcement training scenario for Pasco County Sheriff's Office deputies."]

    scenario_type = form_data.get("scenario_type", "").strip()
    if scenario_type:
        parts.append(f"Scenario type: {scenario_type}")

    location = form_data.get("location", "").strip()
    if location:
        parts.append(f"Location/area: {location}")

    time_of_day = form_data.get("time_of_day", "").strip()
    if time_of_day:
        parts.append(f"Time of day: {time_of_day}")

    weather = form_data.get("weather", "").strip()
    if weather:
        parts.append(f"Weather conditions: {weather}")

    subjects = form_data.get("subjects", "").strip()
    if subjects:
        parts.append(f"Subject(s) involved: {subjects}")

    difficulty = form_data.get("difficulty", "").strip()
    if difficulty:
        parts.append(f"Difficulty level: {difficulty}")

    training_focus = form_data.get("training_focus", "").strip()
    if training_focus:
        parts.append(f"Training focus/objectives: {training_focus}")

    deputy_experience = form_data.get("deputy_experience", "").strip()
    if deputy_experience:
        parts.append(f"Target deputy experience level: {deputy_experience}")

    special_circumstances = form_data.get("special_circumstances", "").strip()
    if special_circumstances:
        parts.append(f"Special circumstances or elements to include: {special_circumstances}")

    additional_notes = form_data.get("additional_notes", "").strip()
    if additional_notes:
        parts.append(f"Additional notes: {additional_notes}")

    # If almost nothing was provided, ask for a random useful scenario
    if len(parts) == 1:
        parts.append("Generate a varied, realistic scenario that would be valuable for deputy training. Choose an appropriate scenario type, location within Pasco County, and complexity level.")

    return "\n".join(parts)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    form_data = request.form.to_dict()
    user_message = build_user_message(form_data)

    def stream_scenario():
        try:
            with client.messages.stream(
                model="claude-opus-4-6",
                max_tokens=4096,
                thinking={"type": "adaptive"},
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_message}]
            ) as stream:
                for text in stream.text_stream:
                    # Send each chunk as a server-sent event
                    yield f"data: {json.dumps({'text': text})}\n\n"

            yield "data: {\"done\": true}\n\n"

        except anthropic.AuthenticationError:
            yield f"data: {json.dumps({'error': 'Invalid API key. Please check your ANTHROPIC_API_KEY environment variable.'})}\n\n"
        except anthropic.RateLimitError:
            yield f"data: {json.dumps({'error': 'Rate limit reached. Please wait a moment and try again.'})}\n\n"
        except anthropic.APIConnectionError:
            yield f"data: {json.dumps({'error': 'Connection error. Please check your internet connection and try again.'})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': f'An error occurred: {str(e)}'})}\n\n"

    return Response(
        stream_with_context(stream_scenario()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        }
    )


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
