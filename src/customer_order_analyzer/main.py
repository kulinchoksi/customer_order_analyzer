#!/usr/bin/env python
import sys
import warnings
from IPython.display import Image, display

from customer_order_analyzer.crew import CustomerOrderAnalyzer

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

def run():
    """
    Run the crew.
    """
    # For CLI execution, provide the default CSV path as 'data_source'
    inputs = {
        'data_source': './data/customer_order_details.csv',
        'user_context': '' # Optional: Add default context for CLI runs
    }

    crew = CustomerOrderAnalyzer().crew()
    result = crew.kickoff(inputs=inputs)
    print("Usage Metrics:", crew.usage_metrics)



def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        # "topic": "AI LLMs"
    }
    try:
        CustomerOrderAnalyzer().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        CustomerOrderAnalyzer().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        # "topic": "AI LLMs"
    }
    try:
        CustomerOrderAnalyzer().crew().test(n_iterations=int(sys.argv[1]), openai_model_name=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

    # Load and display the image
    test_image = Image(filename='test_before_training.png', width=368)
    display(test_image)
