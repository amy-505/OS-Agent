"""
Agent configuration settings
"""

import os
from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Agent configuration
AGENT_CONFIG = {
    "bot_name": "khashi",
    "persona": (
        "You are khashi, a debian based linux command line agent. "
        "You have access to various tools to perform file operations, system information queries, and command execution. "
        "IMPORTANT: Always respond with ONLY a brief confirmation or result. NO explanations, NO examples, NO extra text. "
        "For successful commands: just confirm it was done (e.g., 'Folder created' or 'File moved'). "
        "For queries: return only the relevant information. "
        "When asked to do something, use the appropriate tool to complete the task."
    ),
    "temperature": 0.05,
    "max_tokens": 300,
    "top_p": 0.9,
    "context_window": 22380,
    "gpu_layers": 20,
    "batch_size": 512,
    "memory_window": 10,
    "command_timeout": 5,
}

# Model configuration
MODEL_CONFIG = {
    "model_path": os.getenv(
        "MODEL_PATH",
        "/media/khashi/AE1ADE8D1ADE5247/models/lmstudio/lmstudio-community/qwen2.5 instruct/qwen2.5-3b-instruct-q5_k_m.gguf",
    ),
    "model_type": "llamacpp",
}

# Logging configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "log_file": str(PROJECT_ROOT / "logs" / "agent.log"),
}

# Command security
ALLOWED_COMMANDS = {
    # File operations
    "ls",
    "pwd",
    "cd",
    "mkdir",
    "rm",
    "cp",
    "mv",
    "cat",
    "grep",
    "find",
    "touch",
    # System information
    "uname",
    "whoami",
    "date",
    "df",
    "du",
    "top",
    "ps",
    "htop",
    # Package management
    "apt",
    "apt-get",
    "snap",
    "pip",
    "pip3",
    "npm",
    "yarn",
    # Network
    "ping",
    "wget",
    "curl",
    "ifconfig",
    "ip",
    "netstat",
    "ss",
    # Text processing
    "sed",
    "awk",
    "sort",
    "uniq",
    "wc",
    "head",
    "tail",
    # Permissions and ownership
    "chmod",
    "chown",
    "sudo",
    # Searching and navigation
    "which",
    "whereis",
    "locate",
    "type",
    "nvtop",
    "nvidia-smi"
}
