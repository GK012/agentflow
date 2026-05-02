"""
Central Orchestrator — the brain of the multi-agent system.

The Orchestrator coordinates the workflow: it initializes the Planner to
decompose the problem, dispatches sub-tasks to the Analyst and Coder,
invokes the Reviewer for quality validation, and manages iterative
refinement loops. It tracks the full reasoning chain and generates
the final engineering report.
"""

import uuid
import json
from datetime import datetime
from typing import Any

from agentflow.core.context import WorkflowContext, AgentMessage
from agentflow.core.messaging import MessageBus, Message, MessageType
from agentflow.agents.planner import PlannerAgent
from agentflow.agents.analyst import AnalystAgent
from agentflow.agents.coder import CoderAgent
from agentflow.agents.reviewer import ReviewerAgent


class Orchestrator:
    """Coordinates the multi-agent engineering analysis workflow.

    The Orchestrator implements a structured pipeline:
      1. PLAN  → Planner decomposes the problem
      2. ANALYZE → Analyst performs mathematical modeling
      3. CODE  → Coder generates simulation code
      4. REVIEW → Reviewer validates and may trigger re-work
      5. REPORT → Compile final engineering report

    This demonstrates long-chain reasoning: each step builds on prior steps,
    and the Reviewer can trigger refinement loops (iterative improvement).
    """

    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.bus = MessageBus()

    def run(self, problem_statement: str) -> WorkflowContext:
        """Execute the full multi-agent workflow for a given problem.

        Args:
            problem_statement: Natural language description of the
                              engineering problem to analyze.

        Returns:
            WorkflowContext containing the complete reasoning chain,
            all agent outputs, and the final report.
        """
        ctx = WorkflowContext(
            problem_statement=problem_statement,
            workflow_id=str(uuid.uuid4())[:8],
        )

        self._log_header(ctx)

        # ── Phase 1: Problem Decomposition ──
        self._log_phase("PHASE 1: Problem Decomposition", "🔷")
        planner = PlannerAgent(ctx, self.bus)
        plan = planner.plan()
        ctx.add_message(plan)
        ctx.token_usage["planner"] = self._estimate_tokens(plan)

        # ── Phase 2: Mathematical & Physical Analysis ──
        self._log_phase("PHASE 2: Mathematical Analysis", "🔶")
        analyst = AnalystAgent(ctx, self.bus)
        analysis = analyst.analyze(plan)
        ctx.add_message(analysis)
        ctx.token_usage["analyst"] = self._estimate_tokens(analysis)

        # ── Phase 3: Simulation Code Generation ──
        self._log_phase("PHASE 3: Code Generation & Execution", "🔧")
        coder = CoderAgent(ctx, self.bus)
        code_result = coder.generate_and_run(analysis)
        ctx.add_message(code_result)
        ctx.token_usage["coder"] = self._estimate_tokens(code_result)

        # ── Phase 4: Quality Review & Iterative Refinement ──
        self._log_phase("PHASE 4: Quality Review & Refinement", "🔍")
        reviewer = ReviewerAgent(ctx, self.bus)

        while ctx.iteration_count < ctx.max_iterations:
            ctx.iteration_count += 1
            review = reviewer.review(code_result)

            if review.confidence >= ctx.quality_threshold:
                ctx.add_message(review)
                ctx.token_usage[f"reviewer_{ctx.iteration_count}"] = (
                    self._estimate_tokens(review)
                )
                self._log(f"  ✓ Review passed (confidence={review.confidence:.2f})")
                break
            else:
                self._log(
                    f"  ⚠ Review below threshold "
                    f"(confidence={review.confidence:.2f} < {ctx.quality_threshold})"
                )
                ctx.add_message(review)
                # Trigger re-analysis with reviewer feedback
                revision_msg = reviewer.generate_revision_instructions()
                ctx.add_message(revision_msg)
                refined = coder.refine(revision_msg)
                ctx.add_message(refined)
                code_result = refined

        # ── Phase 5: Final Report ──
        self._log_phase("PHASE 5: Final Engineering Report", "📋")
        report = self._compile_report(ctx)

        self.bus.send(
            Message(
                msg_type=MessageType.WORKFLOW_COMPLETE,
                sender="Orchestrator",
                receiver="all",
                payload={"report": report},
            )
        )

        self._log_footer(ctx)
        return ctx

    def _compile_report(self, ctx: WorkflowContext) -> dict:
        """Compile the final engineering report from all agent outputs."""
        return {
            "workflow_id": ctx.workflow_id,
            "timestamp": datetime.now().isoformat(),
            "problem_statement": ctx.problem_statement,
            "execution_summary": {
                "total_steps": ctx.chain_length,
                "iterations_performed": ctx.iteration_count,
                "agents_involved": 5,
                "messages_exchanged": self.bus.message_count,
                "estimated_tokens_consumed": ctx.estimated_tokens,
            },
            "reasoning_chain": [m.to_dict() for m in ctx.messages],
            "final_results": ctx.shared_state.get("final_results", {}),
            "quality_metrics": {
                "analytical_error": ctx.shared_state.get("analytical_error", "N/A"),
                "mesh_convergence": ctx.shared_state.get("mesh_convergence", "N/A"),
                "reviewer_confidence": (
                    ctx.messages[-1].confidence if ctx.messages else "N/A"
                ),
            },
        }

    @staticmethod
    def _estimate_tokens(message: AgentMessage) -> int:
        """Estimate token usage for an agent message."""
        text = message.content + message.reasoning
        for v in message.data.values():
            if isinstance(v, str):
                text += v
        return len(text) // 4  # Rough estimate: 4 chars ≈ 1 token

    def _log_header(self, ctx: WorkflowContext):
        if not self.verbose:
            return
        print("=" * 70)
        print("  AgentFlow — Multi-Agent Engineering Analysis Platform")
        print("=" * 70)
        print(f"  Workflow ID : {ctx.workflow_id}")
        print(f"  Problem     : {ctx.problem_statement[:60]}...")
        print(f"  Max Iter    : {ctx.max_iterations}")
        print(f"  Quality Th. : {ctx.quality_threshold}")
        print("=" * 70)
        print()

    def _log_phase(self, name: str, icon: str):
        if not self.verbose:
            return
        print(f"{icon} {name}")
        print("-" * 50)

    def _log(self, msg: str):
        if self.verbose:
            print(msg)

    def _log_footer(self, ctx: WorkflowContext):
        if not self.verbose:
            return
        print()
        print("=" * 70)
        print(f"  WORKFLOW COMPLETE — {ctx.workflow_id}")
        print(f"  Chain length       : {ctx.chain_length} reasoning steps")
        print(f"  Iterations         : {ctx.iteration_count}")
        print(f"  Messages exchanged : {self.bus.message_count}")
        print(f"  Estimated tokens   : {ctx.estimated_tokens:,}")
        print("=" * 70)
