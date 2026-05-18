import os
from google.genai import types

def write_file(working_directory, file_path, content):
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))
    valid_path = os.path.commonpath([abs_working_dir, abs_file_path]) == abs_working_dir
    try:
        if not valid_path:
            return f'Error: Cannot write to "{abs_file_path}" as it is outside the permitted working directory'
        elif os.path.isdir(abs_file_path):
            return f'Error: Cannot write to "{abs_file_path}" as it is a directory'
        else:
            parent_dir = os.path.dirname(abs_file_path)
            try:
                os.makedirs(parent_dir, exist_ok = True)
                with open(abs_file_path, "w") as f:
                    f.write(content)
                return f'Successfully wrote to "{abs_file_path}" ({len(content)} characters written)'
            except Exception as e:
                return f"Cannot create parent dirs: {parent_dir} = {e}"
    except Exception as e:
        return f"Error: {e}"

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Overwrites an existing file or writes to a new file if it doesn't exist (and creates required parent dirs safely), constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to write."
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The contents to write to the files as a string",
            )
        },
    ),
)