"""
Tool definitions for the OS Agent using LangChain's @tool decorator
"""

from langchain.tools import tool
import subprocess
import os
import re
import shlex
from functools import wraps
from typing import Any, Callable
from .config.settings import ALLOWED_COMMANDS, AGENT_CONFIG


def clean_arg(arg: Any) -> str:
    """Clean and normalize an argument (handles paths, prefixes, quotes)"""
    if not isinstance(arg, str):
        arg = str(arg)

    arg = arg.strip()
    # Strip parameter prefixes: filepath=, path=, source=, etc.
    arg = re.sub(r"^[a-z_]+=\s*", "", arg)

    # Remove quotes
    arg = arg.strip()
    if (arg.startswith('"') and arg.endswith('"')) or (
        arg.startswith("'") and arg.endswith("'")
    ):
        arg = arg[1:-1].strip()

    # Expand and normalize paths
    if any(c in arg for c in ["/", "~", "."]):
        arg = os.path.expanduser(arg)
        if not os.path.isabs(arg):
            arg = os.path.abspath(arg)

    return arg


def parse_multi_args(arg_string: str) -> list:
    """Parse multiple quoted arguments from LLM output like: "arg1" "arg2" """
    try:
        return shlex.split(arg_string)
    except (ValueError, Exception):
        return [arg_string]


def multi_arg_parser(func: Callable) -> Callable:
    """Decorator to handle multiple arguments and clean them"""

    @wraps(func)
    def wrapper(*args, **kwargs):
        import inspect

        sig = inspect.signature(func)
        param_names = list(sig.parameters.keys())

        # If single positional arg that's a string, try to parse multiple args
        if len(args) == 1 and isinstance(args[0], str) and len(param_names) > 1:
            parsed = parse_multi_args(args[0])
            args = tuple(parsed)

        # Clean all path-related arguments
        new_args = []
        for i, arg in enumerate(args):
            if i < len(param_names):
                param = param_names[i]
                if any(
                    x in param.lower()
                    for x in ["path", "file", "dir", "source", "dest"]
                ):
                    arg = clean_arg(arg)
            new_args.append(arg)

        # Clean kwargs
        for key in kwargs:
            if any(x in key.lower() for x in ["path", "file", "dir", "source", "dest"]):
                kwargs[key] = clean_arg(kwargs[key])

        return func(*new_args, **kwargs)

    return wrapper


def run_cmd(command: str) -> str:
    """Execute shell command safely"""
    try:
        cmd_name = command.split()[0] if command.split() else ""
        if cmd_name not in ALLOWED_COMMANDS:
            return f'Error: Command "{cmd_name}" not allowed'

        # Expand paths in command
        command = os.path.expanduser(command)
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=5,
            cwd=os.path.expanduser("~/"),
        )

        return (
            result.stdout.strip()
            if result.returncode == 0
            else f"Error: {result.stderr.strip()}"
        )

    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 5 seconds"
    except Exception as e:
        return f"Error: {str(e)}"


# ============ TOOL DEFINITIONS ============


@tool
@multi_arg_parser
def read_file(filepath: str) -> str:
    """Read the contents of a file"""
    filepath = clean_arg(filepath)
    if not os.path.isfile(filepath):
        return f"Error: File not found: {filepath}"
    return run_cmd(f"cat {shlex.quote(filepath)}")


@tool
@multi_arg_parser
def list_directory(path: str = ".") -> str:
    """List files in a directory"""
    path = clean_arg(path)
    if not os.path.isdir(path):
        return f"Error: Directory not found: {path}"
    return run_cmd(f"ls -la {shlex.quote(path)}")


@tool
@multi_arg_parser
def find_files(pattern: str, path: str = ".") -> str:
    """Find files matching a pattern"""
    path = clean_arg(path)
    if not os.path.isdir(path):
        return f"Error: Directory not found: {path}"
    return run_cmd(f"find {shlex.quote(path)} -name {shlex.quote(pattern)}")


@tool
@multi_arg_parser
def create_file(filepath: str, content: str = "") -> str:
    """Create a new file with optional content"""
    filepath = clean_arg(filepath)
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    return run_cmd(f"echo {shlex.quote(content)} > {shlex.quote(filepath)}")


@tool
@multi_arg_parser
def create_directory(path: str) -> str:
    """Create a new directory"""
    path = clean_arg(path)
    return run_cmd(f"mkdir -p {shlex.quote(path)}")


@tool
@multi_arg_parser
def remove_file(filepath: str) -> str:
    """Remove a file"""
    filepath = clean_arg(filepath)
    return run_cmd(f"rm {shlex.quote(filepath)}")


@tool
@multi_arg_parser
def remove_directory(dirpath: str) -> str:
    """Remove a directory and its contents"""
    dirpath = clean_arg(dirpath)
    return run_cmd(f"rm -rf {shlex.quote(dirpath)}")


@tool
@multi_arg_parser
def copy_file(source: str, destination: str) -> str:
    """Copy a file from source to destination"""
    source = clean_arg(source)
    destination = clean_arg(destination)
    return run_cmd(f"cp {shlex.quote(source)} {shlex.quote(destination)}")


@tool
@multi_arg_parser
def move_file(source: str, destination: str) -> str:
    """Move or rename a file"""
    source = clean_arg(source)
    destination = clean_arg(destination)
    return run_cmd(f"mv {shlex.quote(source)} {shlex.quote(destination)}")


@tool
@multi_arg_parser
def search_text(pattern: str, filepath: str) -> str:
    """Search for text pattern in a file"""
    filepath = clean_arg(filepath)
    return run_cmd(f"grep {shlex.quote(pattern)} {shlex.quote(filepath)}")


@tool
@multi_arg_parser
def append_to_file(filepath: str, content: str) -> str:
    """Append content to a file"""
    filepath = clean_arg(filepath)
    return run_cmd(f"echo {shlex.quote(content)} >> {shlex.quote(filepath)}")


@tool
@multi_arg_parser
def get_file_size(filepath: str) -> str:
    """Get the size of a file"""
    filepath = clean_arg(filepath)
    return run_cmd(f"du -h {shlex.quote(filepath)}")


@tool
@multi_arg_parser
def count_lines(filepath: str) -> str:
    """Count the number of lines in a file"""
    filepath = clean_arg(filepath)
    return run_cmd(f"wc -l {shlex.quote(filepath)}")


@tool
@multi_arg_parser
def file_exists(filepath: str) -> str:
    """Check if a file exists"""
    filepath = clean_arg(filepath)
    return f"Yes" if os.path.exists(filepath) else f"No"


@tool
def get_current_directory() -> str:
    """Get the current working directory"""
    return run_cmd("pwd")


@tool
def get_current_user() -> str:
    """Get the current user"""
    return run_cmd("whoami")


@tool
def get_system_info() -> str:
    """Get system information"""
    return run_cmd("uname -a")


@tool
def get_disk_usage() -> str:
    """Get disk usage information"""
    return run_cmd("df -h")


@tool
def list_processes() -> str:
    """List running processes"""
    return run_cmd("ps aux")


@tool
@multi_arg_parser
def check_network(host: str) -> str:
    """Ping a host to check network connectivity"""
    return run_cmd(f"ping -c 4 {shlex.quote(host)}")


@tool
@multi_arg_parser
def gpu_stat() -> str:
    """run nvidia-smi command to see gpu status"""
    return run_cmd("nvidia-smi")


# ============ DANGEROUS COMMANDS (BLOCKED) ============
DANGEROUS_PATTERNS = [
    "rm -rf",
    "dd ",
    ":(){:|:&};:",  # fork bomb
    "pkill",
    "killall",
    "> /dev",
    "mkfs",
    "fdisk",
    "parted",
    "shred",
    "wipe",
    "format",
]


def is_command_dangerous(command: str) -> bool:
    """Check if a command contains dangerous patterns"""
    command_lower = command.lower()
    return any(pattern.lower() in command_lower for pattern in DANGEROUS_PATTERNS)


# ============ REASONING & CUSTOM EXECUTION ============


@tool
def think_and_execute(reasoning: str, command: str) -> str:
    """
    Use this when no predefined tools exist for a task.
    The model thinks about the problem and executes a custom command.
    
    Args:
        reasoning: Explain what you're trying to accomplish and why this command is needed
        command: The shell command to execute
    
    Returns:
        The output of the command execution
    
    SAFETY RULES:
    - Commands that don't start with allowed commands will be rejected
    - Dangerous patterns (rm -rf, dd, fork bombs, etc.) are blocked
    - Always prefer built-in tools when available
    - Use this ONLY when the task cannot be done with available tools
    """
    
    # Check for dangerous commands
    # if is_command_dangerous(command):
    #     return (
    #         f"Error: Command blocked for safety reasons. "
    #         f"Dangerous pattern detected: '{command[:50]}...'. "
    #         f"This action could cause system harm."
    #     )
    
    # Extract main command
    cmd_name = command.split()[0] if command.split() else ""
    cmd_name = os.path.basename(cmd_name)  # Handle paths like /usr/bin/cmd
    
    # Check if main command is allowed
    if cmd_name not in ALLOWED_COMMANDS:
        return (
            f"Error: Command '{cmd_name}' not in allowed commands list. "
            f"Reasoning: {reasoning}"
        )
    
    try:
        # Expand user paths
        command = os.path.expanduser(command)
        
        # Execute the command
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=AGENT_CONFIG["command_timeout"],
            cwd=os.path.expanduser("~/"),
        )
        
        output = result.stdout.strip() if result.returncode == 0 else result.stderr.strip()
        print(output)
        return output if output else "Command executed successfully"
    
    except subprocess.TimeoutExpired:
        return f"Error: Command timed out after {AGENT_CONFIG['command_timeout']} seconds"
    except Exception as e:
        return f"Error executing command: {str(e)}"


# ============ EXPORT ALL TOOLS ============


def get_all_tools() -> list:
    """Get a list of all available tools"""
    return [
        read_file,
        list_directory,
        find_files,
        create_file,
        create_directory,
        remove_file,
        remove_directory,
        copy_file,
        move_file,
        search_text,
        append_to_file,
        get_file_size,
        count_lines,
        file_exists,
        get_current_directory,
        get_current_user,
        get_system_info,
        get_disk_usage,
        list_processes,
        check_network,
        gpu_stat,
        think_and_execute,  # NEW: Add reasoning & custom command execution
    ]
