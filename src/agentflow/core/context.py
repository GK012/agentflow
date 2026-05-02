"""
Shared context and memory store for multi-agent collaboration.

This module implements a thread-safe, structured context store that allows
multiple agents to share state, pass intermediate results, and maintain
a coherent reasoning chain across the entire workflow.
"""

from dataclasses import dataclass, field
from typing import Any, Optional
from datetime import datetime
import json


@dataclass
class AgentMessage:
    """A message passed between agents in the collaboration workflow.

    Each message captures the agent's reasoning, output, and confidence,
    forming the links in a long reasoning chain.
    """

    agent_name: str
    role: str  # "planning", "analysis", "coding", "review", "orchestration"
    content: str
    reasoning: str  # The agent's step-by-step reasoning (chain-of-thought)
    data: dict[str, Any] = field(default_factory=dict)
    confidence: float = 1.0  # 0.0 to 1.0
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    parent_message_id: Optional[str] = None  # For tracing reasoning chains

    def to_dict(self) -> dict:
        return {
            "agent_name": self.agent_name,
            "role": self.role,
            "content": self.content,
            "reasoning": self.reasoning,
            "data": self.data,
            "confidence": self.confidence,
            "timestamp": self.timestamp,
            "parent_message_id": self.parent_message_id,
        }


@dataclass
class WorkflowContext:
    """Shared context maintained across the entire multi-agent workflow.

    This is the central state that all agents read from and write to.
    It captures the full reasoning chain — from initial problem statement
    through decomposition, analysis, code generation, and review.
    """

    problem_statement: str
    workflow_id: str
    messages: list[AgentMessage] = field(default_factory=list)
    shared_state: dict[str, Any] = field(default_factory=dict)
    iteration_count: int = 0
    max_iterations: int = 10
    quality_threshold: float = 0.90
    token_usage: dict[str, int] = field(default_factory=dict)

    def add_message(self, message: AgentMessage) -> str:
        """Add a message to the context and return its ID."""
        msg_id = f"{message.agent_name}_{len(self.messages)}"
        self.messages.append(message)
        return msg_id

    @property
    def chain_length(self) -> int:
        """The total length of the reasoning chain so far."""
        return len(self.messages)

    @property
    def estimated_tokens(self) -> int:
        """Estimate total tokens consumed in this workflow."""
        total = 0
        for msg in self.messages:
            total += len(msg.content) // 4 + len(msg.reasoning) // 4
            for v in msg.data.values():
                if isinstance(v, str):
                    total += len(v) // 4
        return total + sum(self.token_usage.values())

    def get_chain_summary(self) -> str:
        """Generate a summary of the full reasoning chain."""
        lines = [f"Workflow: {self.workflow_id}"]
        lines.append(f"Problem: {self.problem_statement[:80]}...")
        lines.append(f"Chain length: {self.chain_length} steps")
        lines.append(f"Iterations: {self.iteration_count}")
        lines.append(f"Estimated tokens: {self.estimated_tokens:,}")
        lines.append("")
        lines.append("Reasoning Chain:")
        for i, msg in enumerate(self.messages):
            lines.append(f"  [{i}] {msg.agent_name} ({msg.role})")
            lines.append(f"      confidence={msg.confidence:.2f}")
        return "\n".join(lines)

    def to_report(self) -> dict:
        """Export the full workflow context as a structured report."""
        return {
            "workflow_id": self.workflow_id,
            "problem_statement": self.problem_statement,
            "chain_length": self.chain_length,
            "iterations": self.iteration_count,
            "estimated_tokens": self.estimated_tokens,
            "messages": [m.to_dict() for m in self.messages],
            "shared_state_keys": list(self.shared_state.keys()),
        }
