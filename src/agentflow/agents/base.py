"""
Base agent class for AgentFlow.

All specialized agents inherit from this base class, which provides
common functionality for context interaction and message generation.
"""

from abc import ABC, abstractmethod
from datetime import datetime

from agentflow.core.context import WorkflowContext, AgentMessage
from agentflow.core.messaging import MessageBus


class BaseAgent(ABC):
    """Abstract base class for all AgentFlow agents."""

    agent_name: str = "BaseAgent"
    role: str = "base"

    def __init__(self, ctx: WorkflowContext, bus: MessageBus):
        self.ctx = ctx
        self.bus = bus

    @abstractmethod
    def execute(self, *args, **kwargs) -> AgentMessage:
        """Execute the agent's primary task."""
        ...

    def _make_message(
        self,
        content: str,
        reasoning: str,
        data: dict | None = None,
        confidence: float = 1.0,
    ) -> AgentMessage:
        """Create a standardized agent message."""
        return AgentMessage(
            agent_name=self.agent_name,
            role=self.role,
            content=content,
            reasoning=reasoning,
            data=data or {},
            confidence=confidence,
            timestamp=datetime.now().isoformat(),
        )

    def _format_output(self, title: str, body: str, details: str = "") -> str:
        """Format agent output for readable terminal display."""
        lines = [f"\n{'='*50}"]
        lines.append(f"  [{self.agent_name}] {title}")
        lines.append(f"{'='*50}")
        lines.append(body)
        if details:
            lines.append(f"\n  Details: {details}")
        return "\n".join(lines)
