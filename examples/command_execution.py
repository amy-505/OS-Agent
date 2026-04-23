"""
Direct command execution example
"""

from src.executor import CommandExecutor

# from src.commands import FileCommands, SystemCommands
from src.utils.logger import setup_logger

logger = setup_logger("CommandExecutor")


def main():
    """Execute commands directly without LLM"""

    executor = CommandExecutor()

    # Use predefined commands
    commands_to_run = [
        SystemCommands.get_current_directory(),
        SystemCommands.get_current_user(),
        FileCommands.list_files(),
        SystemCommands.get_disk_usage(),
    ]

    for cmd in commands_to_run:
        logger.info(f"\nExecuting: {cmd}")
        result = executor.execute(cmd)

        if result["success"]:
            logger.info(f"Output:\n{result['stdout']}")
        else:
            logger.error(f"Error: {result['stderr']}")


if __name__ == "__main__":
    main()
