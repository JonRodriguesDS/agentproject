import os
import subprocess

schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Executes a Python file within the working directory and returns its output",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Describes the file path to execute",
                },
                "args": {
                    "type":"array",
                    "items":{
                        "type":"string", 
                        },
                    "description":"Describe the optional arguments to pass",
                    },
            },
            "required": ["file_path"]
        },
        
    },
}



def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        is_within_working_dir = (
            os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs
        )
        if not is_within_working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        cmd = ["python3", target_path]
        if args:
            cmd.extend(args)

        completed = subprocess.run(
            cmd,
            cwd=working_dir_abs,
            capture_output=True,
            text=True,
            timeout=30,
        )

        output_parts: list[str] = []
        if completed.stdout:
            output_parts.append(f"STDOUT:\n{completed.stdout.rstrip()}")
        if completed.stderr:
            output_parts.append(f"STDERR:\n{completed.stderr.rstrip()}")
        if completed.returncode != 0:
            output_parts.append(f"Process exited with code {completed.returncode}")

        if not output_parts:
            return "No output produced."

        return "\n".join(output_parts)
    except Exception as e:
        return f"Error: executing Python file: {e}"
