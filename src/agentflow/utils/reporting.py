"""
Reporting utilities for AgentFlow — generates structured reports and summaries.

This module produces the final engineering report from the complete
workflow context, suitable for sharing with stakeholders or including
in documentation.
"""

import json
from datetime import datetime
from pathlib import Path

from agentflow.core.context import WorkflowContext


def generate_report(ctx: WorkflowContext, output_dir: str = "results") -> str:
    """Generate a comprehensive engineering report from the workflow context.

    Args:
        ctx: The completed workflow context.
        output_dir: Directory to save the report.

    Returns:
        Path to the generated report file.
    """
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    report = {
        "title": "AgentFlow Engineering Analysis Report",
        "generated_at": datetime.now().isoformat(),
        "workflow_id": ctx.workflow_id,
        "problem_statement": ctx.problem_statement,
        "execution_metrics": {
            "total_agents": 5,
            "reasoning_steps": ctx.chain_length,
            "iterations": ctx.iteration_count,
            "estimated_tokens": ctx.estimated_tokens,
            "messages_exchanged": len(ctx.messages),
        },
        "results": ctx.shared_state.get("final_results", {}),
        "quality_metrics": {
            "analytical_error": ctx.shared_state.get("analytical_error", "N/A"),
            "mesh_convergence": ctx.shared_state.get("mesh_convergence", "N/A"),
        },
        "agent_outputs": [m.to_dict() for m in ctx.messages],
    }

    # Save as JSON
    json_path = output_path / f"report_{ctx.workflow_id}.json"
    with open(json_path, "w") as f:
        json.dump(report, f, indent=2, default=str)

    # Save human-readable summary
    summary_path = output_path / f"summary_{ctx.workflow_id}.txt"
    with open(summary_path, "w") as f:
        f.write(ctx.get_chain_summary())

    return str(json_path)


def generate_token_usage_chart(ctx: WorkflowContext) -> str:
    """Generate a text-based token usage breakdown chart."""
    lines = ["\nToken Usage Breakdown by Agent:", "-" * 45]
    total = ctx.estimated_tokens

    colors = {
        "planner": "🔷",
        "analyst": "🔶",
        "coder": "🔧",
        "reviewer": "🔍",
    }

    for agent_type, tokens in ctx.token_usage.items():
        base_type = agent_type.split("_")[0]
        icon = colors.get(base_type, "📝")
        pct = (tokens / total * 100) if total > 0 else 0
        bar = "█" * int(pct / 2)
        lines.append(
            f"  {icon} {agent_type:20s} {tokens:>10,} tokens ({pct:5.1f}%) {bar}"
        )

    lines.append("-" * 45)
    lines.append(f"  📊 {'TOTAL':20s} {total:>10,} tokens")
    return "\n".join(lines)
