import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    pwd = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(pwd, file_path))
    valid_target = os.path.commonpath([pwd, target_file]) == pwd
    
    if not valid_target:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(target_file):
        return f'Error: "{file_path}" does not exist or is not a regular file'
    
    if not target_file.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file'
    
    try:
        command = ["python", target_file]
        if args:
            command.extend(args)
        result = subprocess.run(command, capture_output=True, text=True, cwd=pwd, timeout=30)
        if result.returncode != 0:
            return f"Error: Process exited with code {result.returncode}:\n{result.stderr}"
        if result.stdout.strip() == "" and result.stderr.strip() == "":
            return "No output produced"
        return f"STDOUT: {result.stdout}\nSTDERR: {result.stderr}"
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python file relative to the working directory with optional arguments, capturing stdout and stderr",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to execute, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional list of arguments to pass to the Python file",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)