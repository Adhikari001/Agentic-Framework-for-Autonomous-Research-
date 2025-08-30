# agents/planner.py

import subprocess
import re
import json

def run_planner_agent(topic: str, model: str = "mistral", questionLimit : int = 4) -> list:
    """
    Use Ollama to generate structured research questions from a topic.
    Returns a list of dicts: [{title: ..., questions: [...]}, ...]
    """
    prompt = f"""
            You are a research planning assistant.
            Break the topic below into 2-3 question.

            provide questions in bullet point 
            ...

            Topic: "{topic}"
        """
    print(f"[INFO] Running planner with model: {model} prompt:\n{prompt.strip()}\n")
    try:
        # Run Ollama model
        result = subprocess.run(
            ["ollama", "run", model],
            input=prompt.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        raw_output = result.stdout.decode("utf-8")
        return parse_mistral_output(raw_output)[:questionLimit]
        
    
    except Exception as e:
        print(f"[ERROR] Planner failed: {e}")
        return []

def parse_mistral_output(output: str) -> list:
       
    questions = []
    for line in output.strip().split("\n"):
        clean_line = re.sub(r"^[\s\-•\d\.\)]*\s*", "", line)  # remove leading -, bullets, numbers
        if clean_line:
            questions.append(clean_line)

    # Convert to JSON string
    return questions
