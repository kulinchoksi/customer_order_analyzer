import sys
import re # Import regex module
import os
from crewai import LLM, Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
# Remove import of CSVSearchTool - it uses vector database which doesn't ensure access to complete dataset
# from crewai_tools import CSVSearchTool
from customer_order_analyzer.tools.comprehensive_data_analyzer import ComprehensiveDataAnalyzer
from customer_order_analyzer.tools.code_interpreter import UnsafeCodeInterpreter
from crewai_tools import CodeInterpreterTool

# import LiteLLM  # Ensure you have this import
# Enable verbose logging for debugging
# LiteLLM.set_verbose = True

# Vertex AI Service Account credentials
import json

file_path = '.secrets/bro-sha-stg-prj-vertexai-1-a6b10bcf0df5.json'
# Load the JSON file
with open(file_path, 'r') as file:
    vertex_credentials = json.load(file)

# Convert the credentials to a JSON string
vertex_credentials_json = json.dumps(vertex_credentials)

llm = LLM(
    # model="gemini/gemini-2.5-pro-exp-03-25",
    # model="openai/gpt-4o",
    # model="gemini/gemini-2.5-flash-preview-04-17",
    model="gemini/gemini-1.5-pro-002",
    # model="gemini/gemini-2.5-pro-preview-05-06",
    temperature=0.0,
    vertex_credentials=vertex_credentials_json,
)

@CrewBase
class CustomerOrderAnalyzer():
    """Data analysis crew"""

    def __init__(self):
        # Instantiate ComprehensiveDataAnalyzer without a hardcoded path
        self.data_tools = {
            'csv_data_to_analyze': ComprehensiveDataAnalyzer(), # No path needed here anymore
        }

        code_interpreter_tool = CodeInterpreterTool(unsafe_mode=True)

        # Add the UnsafeCodeInterpreter tool for direct code execution on the local machine
        # self.code_interpreter = UnsafeCodeInterpreter(working_directory='./data')
        # Add it to the data_tools dictionary so it's available to all agents
        self.data_tools['code_interpreter'] = code_interpreter_tool # self.code_interpreter

        # Define the hook function registry
        self.hooks = {
            "evaluate_planning_feasibility": self.evaluate_planning_feasibility
        }

    def evaluate_planning_feasibility(self, task_output):
        """
        Hook function to evaluate the output of the planning task.
        Checks if the analysis was deemed infeasible and adds a flag to the output.
        """
        # Check for keywords indicating infeasibility in the output text
        # Using regex for a slightly more robust check
        infeasible_pattern = r"(not feasible|cannot perform|unable to analyze|analysis is not possible)"
        output_text = task_output.raw # Get the raw output text

        is_infeasible = re.search(infeasible_pattern, output_text, re.IGNORECASE)

        if is_infeasible:
            # Add a flag or modify the output to clearly signal infeasibility
            task_output.raw = f"[ANALYSIS_INFEASIBLE]\n{task_output.raw}"
            print("HOOK: Analysis marked as infeasible by planning agent.") # Log for debugging
        else:
             print("HOOK: Analysis marked as feasible by planning agent.") # Log for debugging

        # Return the potentially modified task_output
        return task_output

    @agent
    def planning_agent(self) -> Agent:
        """Creates the analysis planning agent"""
        return Agent(
            config=self.agents_config['planning_agent'],
            tools=[
                self.data_tools['csv_data_to_analyze'],
                # self.data_tools['code_interpreter']
            ],
            llm=llm,
        )

    @task
    def analysis_planning(self) -> Task: # Remove user_context param, it's implicit
        """Creates the analysis planning task"""
        # User context is implicitly available from kickoff inputs
        return Task(
            config=self.tasks_config['analysis_planning']
            # No need to explicitly pass context here if relying on kickoff inputs
        )

    @agent
    def calculation_agent(self) -> Agent:
        """Creates the data processing and calculation agent"""
        return Agent(
            config=self.agents_config['calculation_agent'],
            tools=[
                self.data_tools['csv_data_to_analyze'],
                # self.data_tools['code_interpreter']
            ],
            llm=llm,
        )

    @task
    def data_processing(self) -> Task:
        """Creates the data processing task"""
        # This task now relies on the context passed from analysis_planning
        # The description in tasks.yaml guides the agent to check feasibility based on the planning output
        # No hook needed here anymore.
        return Task(
            config=self.tasks_config['data_processing']
        )

    # Removed the incorrect evaluate_analysis_feasibility function previously here

    @agent
    def insight_generation_agent(self) -> Agent:
        """Creates the insight generation agent"""
        return Agent(
            config=self.agents_config['insight_generation_agent'],
            tools=[
                self.data_tools['csv_data_to_analyze'],
                # self.data_tools['code_interpreter']
            ],
            llm=llm,
        )

    @task
    def insight_generation(self) -> Task:
        """Creates the insight generation task"""
        return Task(
            config=self.tasks_config['insight_generation']
        )

    @agent
    def reporting_agent(self) -> Agent:
        """Creates the reporting agent"""
        return Agent(
            config=self.agents_config['reporting_agent'],
            tools=[
                self.data_tools['csv_data_to_analyze'],
                # self.data_tools['code_interpreter']
            ],
            llm=llm,
        )

    @task
    def final_report_assembly(self) -> Task:
        """Creates the final report assembly task"""
        return Task(
            config=self.tasks_config['final_report_assembly']
        )

    @crew
    def crew(self) -> Crew:
        """Creates the CustomerOrderAnalyzer crew"""

        return Crew(
            agents=self.agents, # Agents will inherit this LLM if they don't have one explicitly set
            tasks=self.tasks, # Tasks use their assigned agent's LLM
            # llm=llm, # Set the default LLM for the crew
            process=Process.sequential,
            output_log_file="outputs/logs.txt",
            verbose=True
        )
