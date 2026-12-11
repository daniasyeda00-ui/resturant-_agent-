
from dotenv import load_dotenv
from langsmith import Client

load_dotenv()

client = Client()

dataset_name = "restaurant-support-tests"


# Create dataset if it doesn't exist
if not client.has_dataset(dataset_name=dataset_name):

    dataset = client.create_dataset(
        dataset_name=dataset_name,
        description="Restaurant customer support evaluation dataset"
    )

    examples = [
        {
            "inputs": {
                "question": "What is your refund policy?"
            },
            "outputs": {
                "must_include": "30 minutes"
            }
        },
        {
            "inputs": {
                "question": "How long does delivery take?"
            },
            "outputs": {
                "must_include": "30-45 minutes"
            }
        },
        {
            "inputs": {
                "question": "How can I track my order?"
            },
            "outputs": {
                "must_include": "tracking link"
            }
        },
        {
            "inputs": {
                "question": "Can I cancel my order?"
            },
            "outputs": {
                "must_include": "kitchen"
            }
        },
        {
            "inputs": {
                "question": "Do you offer free delivery?"
            },
            "outputs": {
                "must_include": "free delivery"
            }
        }
    ]

    for example in examples:

        client.create_example(
            inputs=example["inputs"],
            outputs=example["outputs"],
            dataset_id=dataset.id
        )

    print("Dataset created!")

else:
    print("Dataset already exists!")
