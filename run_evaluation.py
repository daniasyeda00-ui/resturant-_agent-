import uuid

from dotenv import load_dotenv
from langsmith.evaluation import evaluate

from main import build_app, process_question
from evaluators import accuracy_evaluator, guardrail_evaluator

load_dotenv()

agent = build_app()


def target(inputs: dict) -> dict:
    # Har evaluation question ko alag thread mein chalate hain taake chat memory mix na ho
    return process_question(agent, inputs["question"], thread_id=f"eval-{uuid.uuid4()}")


if __name__ == "__main__":
    evaluate(
        target,
        data="restaurant-support-tests",
        evaluators=[accuracy_evaluator, guardrail_evaluator],
        experiment_prefix="restaurant-agent",
    )
