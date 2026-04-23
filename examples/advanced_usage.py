"""
Advanced usage example with custom commands
"""

from langchain_community.llms import LlamaCpp
from src.agent import OSAgent
from src.executor import CommandExecutor
from src.commands import FileCommands, SystemCommands
from src.utils.logger import setup_logger
from src.config.settings import AGENT_CONFIG, MODEL_CONFIG

logger = setup_logger("OSAgent-Advanced")


def main():
    """Advanced agent usage with command execution"""

    # Initialize components
    llm = LlamaCpp(
        model_path=MODEL_CONFIG["model_path"],
        n_gpu_layers=AGENT_CONFIG["gpu_layers"],
        n_batch=AGENT_CONFIG["batch_size"],
        n_ctx=AGENT_CONFIG["context_window"],
        temperature=AGENT_CONFIG["temperature"],
        max_tokens=AGENT_CONFIG["max_tokens"],
        verbose=False,
    )

    agent = OSAgent(llm)
    executor = CommandExecutor()

    logger.info("Agent initialized with command executor")

    # Get command suggestions from agent
    queries = [
        "How to check disk usage?",
        "What's the best way to find large files?",
        "How do I list running processes?",
    ]

    for query in queries:
        logger.info(f"\n[Query] {query}")
        response = agent.process_command(query)
        logger.info(f"[Response] {response}")

        # Try to execute if it looks like a command
        if response.startswith(("ls", "find", "ps", "df")):
            logger.info("[Executing...]")
            result = executor.execute(response)
            if result["success"]:
                logger.info(f"[Output] {result['stdout'][:200]}...")
            else:
                logger.error(f"[Error] {result['stderr']}")


if __name__ == "__main__":
    main()
