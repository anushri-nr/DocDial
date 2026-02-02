import os
import json
from google import genai
from dotenv import load_dotenv

load_dotenv()

# Read from .env
API_KEY = os.getenv("GEMINI_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-3-flash-preview")

if not API_KEY:
    raise RuntimeError("GEMINI_KEY not found in environment")

if not MODEL_NAME:
    raise RuntimeError("MODEL_NAME not found in environment")

client = genai.Client(api_key=API_KEY)

def recommend_specialists(symptoms):
    # Takes a list of symptoms and returns specialist recommendations.
    if not symptoms or not isinstance(symptoms, list):
        raise ValueError("Symptoms must be a non-empty list")
    symptoms_text = "\n".join(f"- {symptom}" for symptom in symptoms)
    prompt = f"""
            You are a medical triage assistant.

            Task:
            Given a list of symptoms, suggest which medical specialists a patient should consult.

            Rules:
            - DO NOT provide diagnoses
            - ONLY recommend medical specialists
            - If symptoms are vague or overlap, include "General Physician"
            - If symptoms may indicate an emergency, include "Emergency Medicine"
            - Respond ONLY in valid JSON

            JSON format:
            {{
            "primary_specialist": "string",
            "secondary_specialists": ["string", "string"],
            "notes": "string"
            }}

            Symptoms:
            {symptoms_text}
            """
    
    response= client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        # config=types.generateContentConfig(
        #     thinking_config=types.thinkingConfig(
        #         thinking_level=types.ThinkingLevel.HIGH
        #     )
        # )
    )

    raw_output = response.text

    try:
        return json.loads(raw_output)
    except json.JSONDecodeError:
        raise RuntimeError(f"Invalid JSON returned by model:\n{raw_output}")

if __name__ == "__main__":
    example_symptoms = [
        "chest pain",
        "shortness of breath",
        "fatigue"
    ]

    print("Input symptoms:")
    for s in example_symptoms:
        print(f"- {s}")

    print("\nRecommended specialists:")
    result = recommend_specialists(example_symptoms)
    print(json.dumps(result, indent=2))
