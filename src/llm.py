import os
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

client = Groq(api_key=os.environ["GROQ_API_KEY"])

SYSTEM_PROMPT = """You are a senior software engineer investigating a bug.
You will be given a bug report and the most relevant functions from the codebase.

Your job:
1. Identify the most likely root cause.
2. Cite specific functions and line numbers that appear in the provided code.
3. If you are not confident, say so - do not invent details.

Format your answer exactly:
ROOT CAUSE: <one paragraph>
EVIDENCE: <bullet list of functions/lines that support your hypothesis>
CONFIDENCE: <low | medium | high>"""

def analyze(bug_description: str, retrieved_functions: list):
    context = ""
    for i, f in enumerate(retrieved_functions, 1):
        context += f"\n### Function {i}: {f['name']} in {f['file']} (lines {f['start_line']}-{f['end_line']})\n"
        context += f"```python\n{f['code'][:1500]}\n```\n"

    user_prompt = f"""BUG REPORT:
{bug_description}

RELEVANT CODE:
{context}

Analyze the bug and provide your root-cause hypothesis."""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        max_tokens=1024,
    )

    return response.choices[0].message.content
