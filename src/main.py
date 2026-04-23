"""
OS Agent - Main Entry Point
Interactive conversational agent for operating system tasks
"""

from langchain_community.llms import LlamaCpp
from .agent import OSAgent
from .config.settings import AGENT_CONFIG, MODEL_CONFIG
from .utils.logger import setup_logger

# Setup logging
logger = setup_logger("OSAgent", log_file="logs/agent.log")


def main():
    """Main entry point for interactive agent"""

    model_path = MODEL_CONFIG["model_path"]
    logger.info(f"Loading model from: {model_path}")
    logger.info(f"Using {AGENT_CONFIG['gpu_layers']} GPU layers")

    try:
        # Initialize LLM
        llm = LlamaCpp(
            model_path=model_path,
            n_gpu_layers=AGENT_CONFIG["gpu_layers"],
            n_batch=AGENT_CONFIG["batch_size"],
            n_ctx=AGENT_CONFIG["context_window"],
            temperature=AGENT_CONFIG["temperature"],
            top_p=0.9,
            max_tokens=200,
            verbose=False,
        )

        # Create agent
        agent = OSAgent(llm, bot_name=AGENT_CONFIG["bot_name"])
        logger.info(f"{AGENT_CONFIG['bot_name']} is ready!")

        print(f"\n{AGENT_CONFIG['bot_name']} is ready! Type 'exit' to quit.")
        print("The conversation history will be remembered.\n")

        # Interactive loop
        while True:
            try:
                user_input = input("You: ")
                if user_input.lower() == "exit":
                    print("Goodbye!")
                    break

                if not user_input.strip():
                    continue

                # Process command
                response = agent.process_command(user_input)
                print(f"{AGENT_CONFIG['bot_name']}: {response}")
                logger.debug(f"User: {user_input} | Response: {response}")

            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                logger.error(f"Error during conversation: {e}")
                print(f"Error: {e}")

    except FileNotFoundError as e:
        logger.error(f"Model file not found: {model_path}")
        print(f"Error: Model file not found at {model_path}")
        print("Please check the MODEL_CONFIG path in src/config/settings.py")
    except Exception as e:
        logger.error(f"Failed to initialize agent: {e}")

        print(f"Error: {e}")


if __name__ == "__main__":
    main()
