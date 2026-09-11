class MetroAgentError(Exception):
    """Base error for recoverable application failures."""
class ToolInputError(MetroAgentError):
    pass
class ToolExecutionError(MetroAgentError):
    pass
