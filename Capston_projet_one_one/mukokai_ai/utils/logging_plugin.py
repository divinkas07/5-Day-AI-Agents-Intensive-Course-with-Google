import logging
from utils.database import DatabaseManager

logger = logging.getLogger(__name__)

class AgentLoggingPlugin:
    """
    A simple plugin/wrapper to log agent activities to the database.
    """
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.db = DatabaseManager()

    def log_run_start(self, prompt: str):
        """Log the start of an agent run."""
        self.db.log_agent_event(self.agent_name, "RUN_START", input_data=prompt)
        logger.info(f"[{self.agent_name}] Started run with prompt: {prompt[:50]}...")

    def log_run_end(self, response: str):
        """Log the end of an agent run."""
        self.db.log_agent_event(self.agent_name, "RUN_END", output_data=response)
        logger.info(f"[{self.agent_name}] Finished run.")

    def log_tool_call(self, tool_name: str, tool_input: str, tool_output: str):
        """Log a tool execution."""
        self.db.log_agent_event(self.agent_name, "TOOL_CALL", input_data=f"{tool_name}({tool_input})", output_data=tool_output)
        logger.info(f"[{self.agent_name}] Tool {tool_name} called.")

    def log_error(self, error: str):
        """Log an error."""
        self.db.log_agent_event(self.agent_name, "ERROR", output_data=error)
        logger.error(f"[{self.agent_name}] Error: {error}")
