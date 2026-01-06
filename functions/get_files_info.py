import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    pwd = os.path.abspath(working_directory)
    target_directory = os.path.normpath(os.path.join(pwd, directory))
    valid_target = os.path.commonpath([pwd, target_directory]) == pwd
    
    if not valid_target or not os.path.exists(target_directory):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    
    if not os.path.isdir(target_directory):
        return f'Error: "{directory}" is not a directory'
    
    try:
        with os.scandir(target_directory) as entries:
            files_info = []
            for entry in entries:
                info = entry.stat()
                files_info.append(f"- {entry.name}: file_size={info.st_size} bytes, is_dir={entry.is_dir()}")
            return "\n".join(files_info)
    except Exception as e:
        return f"Error: Unable to access directory '{directory}': {str(e)}"
    
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)