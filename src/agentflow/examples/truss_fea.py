"""
Example: Truss Structure FEA with Iterative Refinement

This example demonstrates a more complex multi-agent workflow involving
a 2D truss structure analysis. It intentionally starts with a coarse
mesh that triggers the Reviewer's refinement loop, demonstrating the
iterative quality improvement process.

Run: python -m agentflow.examples.truss_fea
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from agentflow.core.orchestrator import Orchestrator


def main():
    problem = (
        "Analyze a 2D steel truss bridge structure with 5 nodes and 7 members "
        "under a 10kN load at the center bottom node. The truss is supported "
        "by pinned supports at both bottom corner nodes. Each member has a "
        "cross-sectional area of 0.001 m². Determine member forces, support "
        "reactions, and maximum displacement. Use both method of joints "
        "(analytical) and direct stiffness FEA method (numerical)."
    )

    print("=" * 70)
    print("  AgentFlow Demo — Truss Structure FEA with Refinement Loop")
    print("=" * 70)
    print()
    print("  This demo showcases the iterative refinement capability.")
    print("  An intentionally coarse initial mesh triggers the Reviewer")
    print("  to request re-analysis with higher mesh density.")
    print()

    orchestrator = Orchestrator(verbose=True)
    ctx = orchestrator.run(problem)

    summary = ctx.get_chain_summary()
    print()
    print(summary)

    return ctx


if __name__ == "__main__":
    main()
