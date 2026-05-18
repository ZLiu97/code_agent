import os
import subprocess
from google.genai import types

def run_python_file(working_directory: str, file_path: str, args=None):
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))
    valid_path = os.path.commonpath([abs_working_dir, abs_file_path]) == abs_working_dir
    if not valid_path:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(abs_file_path):
        return f'Error: "{file_path}" does not exist or is not a regular file'
    if not abs_file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file'
    try:
        command = ["python3", abs_file_path]
        if args:
            command.extend(args)
        output = subprocess.run(
            command,
            cwd = abs_working_dir,
            text = True,
            timeout=30, 
            capture_output=True
        )
        final_string =  f"""
        STDOUT: {output.stdout}
        STDERR: {output.stderr}
        """
        if output.stdout == "" and output.stderr == "":
            final_string = "No output produced.\n"
        if output.returncode != 0:
            final_string += f"Process exited with code {output.returncode}"
        return final_string
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a python file with the python3 intepreter. Accepts additional CLI args as an optional array.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file to run, relative to the working directory"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="An optional array of strings to be used as the CLI args for the Python file.",
                items=types.Schema(type=types.Type.STRING)
            )
        },
    ),
)
