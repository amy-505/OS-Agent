"""
Core Agent class for OS command processing
"""

from langchain_core.prompts import PromptTemplate
from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_classic.memory import ConversationBufferWindowMemory

from .tools import (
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
    get_system_info,
    get_current_user,
    get_current_directory,
    get_disk_usage,
    list_processes,
    check_network,
    gpu_stat,
    think_and_execute,  # NEW: Reasoning & custom command execution
)
from .config.settings import AGENT_CONFIG


class OSAgent:
    """Operating System Agent that processes user commands using LLM with tools"""

    def __init__(self, llm, bot_name="khast"):
        self.llm = llm
        self.bot_name = bot_name
        self.memory = ConversationBufferWindowMemory(k=10)
        self.tools = self._get_tools()
        self.agent_executor = self._setup_agent()

    def _get_tools(self):
        """Get all available tools"""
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
            get_system_info,
            get_current_user,
            get_current_directory,
            get_disk_usage,
            list_processes,
            check_network,
            gpu_stat,
            think_and_execute,  # NEW: Use for custom reasoning & commands
        ]

    def _setup_agent(self):
        """Setup the ReAct agent with tools"""

        # Build template - escape literal braces with double braces
        persona = AGENT_CONFIG["persona"]
        template = (
            persona
            + """

You have access to the following tools:

{tools}

IMPORTANT RULES:
1. ALWAYS prefer using the predefined tools above when available
2. ONLY use 'think_and_execute' when NO other tool can accomplish the task
3. When using 'think_and_execute', provide clear reasoning FIRST, then the command
4. For 'think_and_execute': Reason about what you're trying to do and WHY this specific command is needed

IMPORTANT PATH HANDLING RULES:
- Always provide file paths as simple strings (e.g., "x.txt", "~/x.txt", "/home/user/file.txt")
- For relative paths, use current directory or home directory (~)
- Do NOT include "path=" prefix in tool arguments
- The system will automatically expand ~ to the home directory

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action (use simple format: "filepath" not "path=filepath")
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: a brief, concise response (max 1 sentence)
FALLBACK REASONING MODE:
- If no predefined tool matches the user's request, use 'think_and_execute'
- Provide your reasoning about WHY you need this custom command
- Example: "Reasoning: User wants to compress files which requires tar command. Command: tar -czf archive.tar.gz file.txt"

Begin!

Question: {input}
{agent_scratchpad}"""
        )

        prompt = PromptTemplate(
            template=template,
            input_variables=["input", "agent_scratchpad", "tools", "tool_names"],
        )

        agent = create_react_agent(self.llm, self.tools, prompt)

        return AgentExecutor.from_agent_and_tools(
            agent=agent,
            tools=self.tools,
            verbose=True,
            max_iterations=9,
            early_stopping_method="force",
            handle_parsing_errors=True,
        )

    def process_command(self, user_input):
        """Process user command using the agent with tools"""
        try:
            response = self.agent_executor.invoke(
                {
                    "input": user_input,
                }
            )

            result = response.get("output", "")

            if result:
                # Extract just the final answer
                if "Final Answer:" in result:
                    result = result.split("Final Answer:")[-1].strip()

                # Remove markdown formatting
                result = result.strip("*`#")

                # Truncate to first sentence or 150 chars, whichever is shorter
                if len(result) > 150:
                    # Find first period, question mark, or newline
                    for delimiter in [".", "?", "\n"]:
                        if delimiter in result[:150]:
                            result = result[: result.index(delimiter) + 1]
                            break
                    else:
                        result = result[:150] + "..."

                result = result.strip()

            return result if result else "Done"

        except Exception as e:
            return f"Error: {str(e)}"

    def reset_memory(self):
        """Clear conversation history"""
        self.memory.clear()

    def get_memory_summary(self):
        """Get current memory buffer"""
        return self.memory.buffer
