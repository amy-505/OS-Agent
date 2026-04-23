"""
Tool definitions for the OS Agent using LangChain's @tool decorator
"""

from langchain.tools import tool
import subprocess
import os
import shlex
import json
from .config.settings import ALLOWED_COMMANDS


def parse_tool_input(value, key_name=None):
    """
    Parse tool input that might be JSON-formatted.
    If value is a JSON string with a key_name, extract that key's value.
    Otherwise, return the value as-is.
    """
    if not isinstance(value, str):
        return value
    
    # If key_name is provided, try to parse as JSON and extract that key
    if key_name:
        try:
            parsed = json.loads(value)
            if isinstance(parsed, dict) and key_name in parsed:
                return parsed[key_name]
        except (json.JSONDecodeError, TypeError):
            pass
    
    # Otherwise, try to parse as JSON and return if dict-like, else return as-is
    try:
        parsed = json.loads(value)
        if isinstance(parsed, dict):
            # If it's a dict with a single key, return that value
            if len(parsed) == 1:
                return list(parsed.values())[0]
            # Otherwise return the dict (shouldn't happen for tool inputs)
            return parsed
    except (json.JSONDecodeError, TypeError):
        pass
    
    return value


def execute_shell_command(command: str) -> str:
    """
    Execute a shell command safely. (Internal helper - not a tool)

    Args:
        command: The shell command to execute

    Returns:
        The command output or error message
    """

    try:
        cmd_name = command.split()[0]
        if cmd_name not in ALLOWED_COMMANDS:
            return f'Error: Command "{cmd_name}" is not allowed'

        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=5,
            cwd=os.path.expanduser("~"),
        )

        if result.returncode == 0:
            return (
                result.stdout.strip()
                if result.stdout
                else "(command executed successfully)"
            )
        else:
            return f"Error: {result.stderr.strip()}"

    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 5 seconds"
    except Exception as e:
        return f"Error: {str(e)}"

@tool
def test():
    """A simple test tool to verify the agent is working"""
    return "Test successful! The OS Agent is working."

@tool
def list_directory(path: str = ".") -> str:
    """List files in a directory"""
    path = path.strip('"').strip("'")
    path = os.path.expanduser(path)
    return execute_shell_command(f"ls -la {shlex.quote(path)}")


@tool
def create_directory(path: str) -> str:
    """Create a new directory"""
    path = path.strip('"').strip("'")
    path = os.path.expanduser(path)
    return execute_shell_command(f"mkdir -p {shlex.quote(path)}")


@tool
def remove_file(filepath: str) -> str:
    """Remove a file"""
    filepath = filepath.strip('"').strip("'")
    filepath = os.path.expanduser(filepath)
    return execute_shell_command(f"rm {shlex.quote(filepath)}")


@tool
def remove_directory(dirpath: str) -> str:
    """Remove a directory and its contents"""
    dirpath = dirpath.strip('"').strip("'")
    dirpath = os.path.expanduser(dirpath)
    return execute_shell_command(f"rm -rf {shlex.quote(dirpath)}")


@tool
def copy_file(source: str, destination: str) -> str:
    """Copy a file from source to destination"""
    source = source.strip('"').strip("'")
    destination = destination.strip('"').strip("'")
    source = os.path.expanduser(source)
    destination = os.path.expanduser(destination)
    return execute_shell_command(f"cp {shlex.quote(source)} {shlex.quote(destination)}")


@tool
def move_file(source: str, destination: str) -> str:
    """Move or rename a file"""
    source = source.strip('"').strip("'")
    destination = destination.strip('"').strip("'")
    source = os.path.expanduser(source)
    destination = os.path.expanduser(destination)
    return execute_shell_command(f"mv {shlex.quote(source)} {shlex.quote(destination)}")


@tool
def read_file(filepath: str) -> str:
    """Read the contents of a file"""
    filepath = filepath.strip('"').strip("'")
    filepath = os.path.expanduser(filepath)
    return execute_shell_command(f"cat {shlex.quote(filepath)}")


@tool
def find_files(pattern: str, path: str = ".") -> str:
    """Find files matching a pattern"""
    pattern = pattern.strip('"').strip("'")
    path = path.strip('"').strip("'")
    path = os.path.expanduser(path)
    return execute_shell_command(
        f"find {shlex.quote(path)} -name {shlex.quote(pattern)}"
    )


@tool
def search_text(pattern: str, filepath: str) -> str:
    """Search for text pattern in a file"""
    pattern = pattern.strip('"').strip("'")
    filepath = filepath.strip('"').strip("'")
    filepath = os.path.expanduser(filepath)
    return execute_shell_command(f"grep {shlex.quote(pattern)} {shlex.quote(filepath)}")


@tool
def get_system_info() -> str:
    """Get system information"""
    return execute_shell_command("uname -a")


@tool
def get_current_user() -> str:
    """Get the current user"""
    return execute_shell_command("whoami")


@tool
def get_current_directory() -> str:
    """Get the current working directory"""
    return execute_shell_command("pwd")


@tool
def get_disk_usage() -> str:
    """Get disk usage information"""
    return execute_shell_command("df -h")


@tool
def list_processes() -> str:
    """List running processes"""
    return execute_shell_command("ps aux")


@tool
def check_network(host: str) -> str:
    """Ping a host to check network connectivity"""
    host = host.strip('"').strip("'")
    return execute_shell_command(f"ping -c 4 {shlex.quote(host)}")
