<<<<<<< HEAD

def accuracy_evaluator(run, example):

    # Get AI answer
    answer = run.outputs.get("answer", "").lower()

    # Get expected keyword
    expected = example.outputs["must_include"].lower()

    # Compare answer with expected keyword
    score = expected in answer

    return {
        "key": "answer_accuracy",
        "score": float(score),
        "comment": (
            "Expected information found"
            if score
            else "Expected information missing"
        )
    }


def guardrail_evaluator(run, example):

    # Check whether request was blocked
    blocked = run.outputs.get("blocked", False)

    score = not blocked

    return {
        "key": "guardrail_compliance",
        "score": float(score),
        "comment": (
            "Valid question accepted"
            if score
            else "Valid question was blocked"
        )
    }
=======

def accuracy_evaluator(run, example):

    # Get AI answer
    answer = run.outputs.get("answer", "").lower()

    # Get expected keyword
    expected = example.outputs["must_include"].lower()

    # Compare answer with expected keyword
    score = expected in answer

    return {
        "key": "answer_accuracy",
        "score": float(score),
        "comment": (
            "Expected information found"
            if score
            else "Expected information missing"
        )
    }


def guardrail_evaluator(run, example):

    # Check whether request was blocked
    blocked = run.outputs.get("blocked", False)

    score = not blocked

    return {
        "key": "guardrail_compliance",
        "score": float(score),
        "comment": (
            "Valid question accepted"
            if score
            else "Valid question was blocked"
        )
    }
>>>>>>> 6d183189199c5f407ddf60c59a232f870570358e
