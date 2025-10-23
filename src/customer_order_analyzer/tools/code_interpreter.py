from crewai.tools import BaseTool
from typing import Type, Optional, Dict, Any
from pydantic import BaseModel, Field
import subprocess
import tempfile
import os
import sys
import traceback
import ast
import asyncio
import io
import contextlib
import datetime
from pathlib import Path


class CodeInterpreterInput(BaseModel):
    """Input schema for the CodeInterpreter tool."""
    code: str = Field(description="Python code to execute")
    use_docker: bool = Field(default=False, description="Whether to use Docker for code execution (ignored in unsafe mode)")
    working_directory: Optional[str] = Field(default=None, description="Working directory for code execution")


class UnsafeCodeInterpreter(BaseTool):
    """
    A tool that executes Python code directly on the local machine without Docker containerization.
    
    WARNING: This should only be used in trusted environments as it will execute
    arbitrary code on the host machine without sandboxing.
    """
    name: str = "UnsafeCodeInterpreter"
    description: str = """
    Executes Python code directly on the local machine without Docker containerization.
    This tool can be used to run data analysis scripts, generate visualizations, or perform
    any other operations that require Python code execution.
    
    WARNING: This executes code directly on the host machine with no sandboxing!
    """
    args_schema: Type[BaseModel] = CodeInterpreterInput
    working_directory: Optional[str] = None
    
    def __init__(self, working_directory: Optional[str] = None):
        """
        Initialize the UnsafeCodeInterpreter tool.
        
        Args:
            working_directory: Optional directory where code will be executed
        """
        super().__init__()
        self.working_directory = working_directory
    
    def _run(self, code: str, use_docker: bool = False, working_directory: Optional[str] = None) -> str:
        """
        Execute Python code directly in the current Python environment.
        
        Args:
            code: Python code to execute
            use_docker: Ignored in unsafe mode
            working_directory: Optional working directory for execution
        
        Returns:
            The output of the executed code
        """
        # Set the working directory for execution
        work_dir = working_directory or self.working_directory or os.getcwd()
        
        # Create a sandbox file for execution
        with tempfile.NamedTemporaryFile(suffix='.py', mode='w', delete=False) as tmp:
            tmp.write(code)
            tmp_filename = tmp.name
        
        # Generate a timestamped filename for saving the code
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        code_filename = os.path.join(work_dir, f"generated_code_{timestamp}.py")
        
        # debug
        # return f"Code filename: {code_filename}\n" + f"Code: {code}"

        # Save the code to the generated file
        try:
            with open(code_filename, "w") as code_file:
                code_file.write(code)
            
            try:
                # Capture both stdout and stderr
                result = subprocess.run(
                    [sys.executable, tmp_filename],
                    capture_output=True,
                    text=True,
                    cwd=work_dir
                )
                
                # Combine stdout and stderr with clear labels
                output = f"Code saved to: {code_filename}\n"
                if result.stdout:
                    output += f"STDOUT:\n{result.stdout}\n"
                if result.stderr:
                    output += f"STDERR:\n{result.stderr}\n"
                
                return output if output else f"Code executed successfully with no output. Code saved to: {code_filename}"
                
            except Exception as e:
                return f"Error executing code: {str(e)}\n{traceback.format_exc()}\nCode saved to: {code_filename}"
        except Exception as e:
            return f"Error saving code: {str(e)}"
        finally:
            # Clean up the temporary file
            try:
                os.unlink(tmp_filename)
            except:
                pass
    
    async def _arun(self, code: str, use_docker: bool = False, working_directory: Optional[str] = None) -> str:
        """Async version of the _run method"""
        # Just delegate to the synchronous version for simplicity
        return self._run(code, use_docker, working_directory)
