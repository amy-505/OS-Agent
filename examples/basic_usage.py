"""
Basic usage example of OS Agent
"""

from langchain_community.llms import LlamaCpp
from src.agent import OSAgent
from src.utils.logger import setup_logger
from src.config.settings import AGENT_CONFIG, MODEL_CONFIG

# Setup logging
logger = setup_logger("OSAgent", log_file="logs/agent.log")


def main():
    """Simple agent usage example"""
    logger.info("Initializing OS Agent...")

    try:
        # Initialize LLM
        llm = LlamaCpp(
            model_path=MODEL_CONFIG["model_path"],
            n_gpu_layers=AGENT_CONFIG["gpu_layers"],
            n_batch=AGENT_CONFIG["batch_size"],
            n_ctx=AGENT_CONFIG["context_window"],
            temperature=AGENT_CONFIG["temperature"],
            top_p=AGENT_CONFIG["top_p"],
            max_tokens=AGENT_CONFIG["max_tokens"],
            verbose=False,
        )

        # Create agent
        agent = OSAgent(llm, bot_name=AGENT_CONFIG["bot_name"])
        logger.info("Agent ready!")

        # Example commands
        commands = [
            "What is the current directory?",
            "List all files here",
            "Show system information",
        ]

        for cmd in commands:
            logger.info(f"User: {cmd}")
            response = agent.process_command(cmd)
            logger.info(f"Agent: {response}\n")

    except Exception as e:
        logger.error(f"Error: {e}")


if __name__ == "__main__":
    main()
