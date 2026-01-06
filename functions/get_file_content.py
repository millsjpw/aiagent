import os
from google.genai import types
from config import MAX_CHARS

def get_file_content(working_directory, file_path):
    pwd = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(pwd, file_path))
    valid_target = os.path.commonpath([pwd, target_file]) == pwd
    
    if not valid_target or not os.path.exists(target_file):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(target_file):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    
    try:
        with open(target_file, 'r') as file:
            content = file.read(MAX_CHARS)
            if file.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return content
    except Exception as e:
        return f"Error: Unable to read file '{file_path}': {str(e)}"
    
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads the content of a specified file relative to the working directory, truncated to a maximum number of characters",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to read content from, relative to the working directory",
            ),
        },
    ),
)