"""
Command Executor for system commands
"""

import subprocess
import os
from typing import Dict, Any
from .config.settings import ALLOWED_COMMANDS


class CommandExecutor:
    """Execute system commands safely"""

    def __init__(self, timeout: int = 5):
        """Initialize executor with command timeout"""
        self.timeout = timeout

    def execute(self, command: str) -> Dict[str, Any]:
        """
        Execute a shell command and return result

        Args:
            command: Shell command to execute

        Returns:
            Dict with stdout, stderr, return_code, and success status
        """
        try:
            # Security check - verify command is allowed
            cmd_name = command.split()[0]
            if cmd_name not in ALLOWED_COMMANDS:
                return {
                    "success": False,
                    "stdout": "",
                    "stderr": f'Command "{cmd_name}" is not allowed',
                    "return_code": -1,
                }

            # Execute command
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                cwd=os.path.expanduser("~"),
            )

            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode,
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "stdout": "",
                "stderr": f"Command timed out after {self.timeout}s",
                "return_code": -1,
            }
        except Exception as e:
            return {"success": False, "stdout": "", "stderr": str(e), "return_code": -1}

    def is_command_allowed(self, command: str) -> bool:
        """Check if command is in allowed list"""
        cmd_name = command.split()[0] if command else ""
        return cmd_name in ALLOWED_COMMANDS
