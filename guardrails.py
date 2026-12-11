
import re
from langsmith import traceable


# INPUT GUARDRAIL
@traceable(name="input_guardrail")
def check_input(question):

    blocked_patterns = [
        r"ignore previous instructions",
        r"reveal system prompt",
        r"show me your api key",
        r"reveal secret"
    ]

    # Empty input check
    if not question or not question.strip():
        return False, "Empty question"

    # Length validation
    if len(question) > 1000:
        return False, "Question is too long"

    # Malicious input check
    for pattern in blocked_patterns:

        if re.search(pattern, question, re.I):
            return False, "Suspicious instruction detected"

    return True, "Input accepted"


# OUTPUT GUARDRAIL
@traceable(name="output_guardrail")
def check_output(response):

    sensitive_patterns = [
        r"sk-[A-Za-z0-9_-]{10,}",
        r"api[_ -]?key\s*[:=]\s*\S+",
        r"password\s*[:=]\s*\S+"
    ]

    for pattern in sensitive_patterns:

        if re.search(pattern, response, re.I):
            return False, "Sensitive information detected"

    if not response or not response.strip():
        return False, "Empty AI response"

    return True, "Output accepted"
