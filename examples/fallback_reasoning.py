"""
Example: Using the Think & Execute (Fallback Reasoning) Feature

This example demonstrates how the agent uses reasoning and custom command
execution when no predefined tools are available for a task.
"""

from src.agent import OSAgent
from langchain_community.llms.ollama import Ollama

# Initialize the LLM
llm = Ollama(
    model="qwen2.5:3b-instruct-q5_k_m",
    base_url="http://localhost:11434",
    temperature=0.05,
)

# Create the agent
agent = OSAgent(llm=llm, bot_name="khashi")

# Example 1: Task that requires custom reasoning
# The agent doesn't have a predefined "compress" tool, so it uses think_and_execute
print("=" * 60)
print("Example 1: Compress Files")
print("=" * 60)
result = agent.process_command("Compress all .txt files in my home directory into a tar.gz archive")
print(f"Result: {result}\n")

# Example 2: Network troubleshooting
# Uses think_and_execute for tcpdump which isn't in predefined tools
print("=" * 60)
print("Example 2: Network Analysis (Custom Command)")
print("=" * 60)
result = agent.process_command("Show active network connections and listening ports")
print(f"Result: {result}\n")

# Example 3: Using predefined tools (prefers them over think_and_execute)
print("=" * 60)
print("Example 3: File Operation (Uses Predefined Tool)")
print("=" * 60)
result = agent.process_command("List all files in the home directory")
print(f"Result: {result}\n")

# Example 4: Complex task requiring reasoning
print("=" * 60)
print("Example 4: System Monitoring")
print("=" * 60)
result = agent.process_command("Find all running Python processes and show their memory usage")
print(f"Result: {result}\n")

# Example 5: Fallback reasoning when no tool exists
print("=" * 60)
print("Example 5: Search in Multiple Files")
print("=" * 60)
result = agent.process_command("Find all occurrences of 'error' in all log files")
print(f"Result: {result}\n")


"""
HOW THE FALLBACK REASONING WORKS:

1. PRIORITY SYSTEM:
   - First: Check if a predefined tool can handle the task
   - Second: If not, use think_and_execute for custom commands

2. AGENT DECISION FLOW:
   User Request
      ↓
   Does predefined tool exist? → YES → Use that tool
      ↓ NO
   Can I reason about this? → Use think_and_execute with:
      - Clear reasoning about the task
      - The appropriate shell command
   
3. SAFETY CHECKS (Built-in):
   - Blocks dangerous commands (rm -rf, dd, fork bombs, etc.)
   - Validates commands against ALLOWED_COMMANDS list
   - Enforces timeout limits (default 5 seconds)
   
4. EXAMPLES OF FALLBACK USAGE:
   
   a) Compression:
      Thought: User wants to compress files but no compress tool exists
      Reasoning: Need to use tar command for compression
      Command: tar -czf archive.tar.gz *.txt
   
   b) Network troubleshooting:
      Thought: Standard tools don't cover netstat/ss options needed
      Reasoning: Using ss command to show active connections
      Command: ss -tulpn
   
   c) Log analysis:
      Thought: Need to search in multiple files at once
      Reasoning: Using find with grep to search across files
      Command: find . -name "*.log" -exec grep -l "error" {} \;
"""

