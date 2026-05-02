"""
Inter-agent communication protocol.

Defines a structured message-passing protocol that enables specialized
agents to communicate, pass partial results, and maintain a coherent
reasoning chain across multiple collaborative steps.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Any


class MessageType(Enum):
    """Types of messages in the inter-agent communication protocol."""

    TASK_ASSIGNMENT = "task_assignment"  # Orchestrator assigns work to an agent
    RESULT = "result"  # Agent returns its output
    REQUEST_REVIEW = "request_review"  # Agent asks Reviewer for validation
    REVIEW_FEEDBACK = "review_feedback"  # Reviewer provides feedback
    REVISION_REQUEST = "revision_request"  # Reviewer asks for re-work
    STATUS_UPDATE = "status_update"  # Progress notification
    ERROR = "error"  # Error notification
    WORKFLOW_COMPLETE = "workflow_complete"  # Final signal


@dataclass
class Message:
    """A structured message in the inter-agent communication protocol."""

    msg_type: MessageType
    sender: str
    receiver: str
    payload: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_log_line(self) -> str:
        """Format as a readable log line for terminal output."""
        emoji_map = {
            MessageType.TASK_ASSIGNMENT: "📋",
            MessageType.RESULT: "✅",
            MessageType.REQUEST_REVIEW: "🔍",
            MessageType.REVIEW_FEEDBACK: "💬",
            MessageType.REVISION_REQUEST: "🔄",
            MessageType.STATUS_UPDATE: "📊",
            MessageType.ERROR: "❌",
            MessageType.WORKFLOW_COMPLETE: "🏁",
        }
        emoji = emoji_map.get(self.msg_type, "📝")
        return f"  {emoji} [{self.sender} → {self.receiver}] {self.msg_type.value}"


class MessageBus:
    """A simple message bus for inter-agent communication.

    In a production system this would be replaced with a proper message
    queue (Redis, RabbitMQ, etc.). For demonstration, we use in-memory
    message passing with structured logging.
    """

    def __init__(self):
        self.history: list[Message] = []

    def send(self, message: Message) -> None:
        """Send a message between agents."""
        self.history.append(message)

    def get_history(self) -> list[Message]:
        """Get the full message history."""
        return self.history

    def get_messages_by_type(self, msg_type: MessageType) -> list[Message]:
        """Filter message history by type."""
        return [m for m in self.history if m.msg_type == msg_type]

    @property
    def message_count(self) -> int:
        """Total number of messages exchanged."""
        return len(self.history)
