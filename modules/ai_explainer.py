

import os
from dotenv import load_dotenv
from groq import Groq

# Load API key from the project .env file
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(ENV_PATH)

MODEL_NAME = "openai/gpt-oss-120b"


def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "Groq API key is missing. Check your .env file."
        )

    return Groq(api_key=api_key)


def generate_response(prompt):
    client = get_groq_client()

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_completion_tokens=1000
    )

    return response.choices[0].message.content


def generate_ai_explanation(
    message,
    prediction,
    confidence,
    risk_level,
    findings=None
):
    try:
        prompt = f"""
You are SentinelIQ, a professional cybersecurity
threat intelligence assistant.

Analyze the following machine learning results.

Message:
{message}

Predicted Category:
{prediction}

Model Confidence:
{confidence}%

Risk Level:
{risk_level}

Detected Findings:
{findings or "No additional findings"}

Provide the following:

1. Explain why this message may be suspicious or safe.
2. Identify important warning signs.
3. Explain the possible cybersecurity risks.
4. Recommend practical safety actions.
5. Give a short final assessment.

Use simple, professional language.
Do not claim certainty.
Do not invent facts.
Explain that model confidence is only an estimate.
"""

        return generate_response(prompt)

    except Exception as error:
        print("Message AI explanation error:", repr(error))
        return (
            "AI message explanation is temporarily unavailable. "
            "Please check your Groq API key, model access, "
            "and internet connection."
        )


def generate_url_explanation(
    url,
    risk_score,
    risk_level,
    findings
):
    try:
        prompt = f"""
You are SentinelIQ, a professional cybersecurity
URL investigation assistant.

Analyze the following URL analysis results.

URL:
{url}

Rule-Based Risk Score:
{risk_score}/100

Risk Level:
{risk_level}

Detected Findings:
{findings}

Explain the following:

1. Why this URL may be suspicious.
2. Explain each detected warning sign.
3. Describe possible security risks.
4. Recommend safety precautions.
5. Explain what additional checks are required.
6. Give a short final assessment.

IMPORTANT:
- This is basic URL-pattern analysis.
- Do not claim that you visited the website.
- Do not claim that you scanned the website.
- Do not invent domain reputation information.
- A low risk score does not guarantee safety.
- Use simple, professional language.
"""

        return generate_response(prompt)

    except Exception as error:
        print("URL AI explanation error:", repr(error))
        return (
            "AI URL explanation is temporarily unavailable. "
            "Please check your Groq API key, model access, "
            "and internet connection."
        )
