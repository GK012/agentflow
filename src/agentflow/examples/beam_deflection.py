"""
Example: Cantilever Beam Deflection Analysis

This example demonstrates the full multi-agent workflow for analyzing
a steel cantilever beam under a concentrated tip load. It showcases:
- Problem decomposition (PlannerAgent)
- Mathematical analysis (AnalystAgent)
- FEA code generation and execution (CoderAgent)
- Quality review and validation (ReviewerAgent)
- Iterative refinement with mesh convergence study

Run: python -m agentflow.examples.beam_deflection
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from agentflow.core.orchestrator import Orchestrator


def main():
    """Run the cantilever beam deflection analysis demo."""
    problem = (
        "Analyze a 2m steel cantilever beam with rectangular cross-section "
        "(0.1m width × 0.2m height) under a 5kN downward concentrated load "
        "at the free end. Determine the maximum deflection, maximum bending "
        "stress, and factor of safety. Compare analytical Euler-Bernoulli "
        "beam theory results with Finite Element Analysis. Verify mesh "
        "convergence and validate solution accuracy."
    )

    print("=" * 70)
    print("  AgentFlow Demo — Cantilever Beam Deflection Analysis")
    print("=" * 70)
    print()
    print("  This demo runs a 5-agent collaborative workflow:")
    print("    1. PlannerAgent  → Decomposes the problem")
    print("    2. AnalystAgent  → Computes analytical solution")
    print("    3. CoderAgent    → Generates & runs FEA code")
    print("    4. ReviewerAgent → Validates and quality-checks")
    print("    5. Orchestrator  → Coordinates the full pipeline")
    print()
    print(f"  Problem: {problem[:80]}...")
    print()

    orchestrator = Orchestrator(verbose=True)
    ctx = orchestrator.run(problem)

    # Generate summary report
    print()
    print("=" * 70)
    print("  FINAL WORKFLOW SUMMARY")
    print("=" * 70)
    summary = ctx.get_chain_summary()
    print(summary)

    print()
    print("  Workflow demonstrates:")
    print("  ✓ Long-chain reasoning (7+ sequential reasoning steps)")
    print("  ✓ Multi-agent collaboration (5 specialized agents)")
    print("  ✓ Code generation & execution (150+ lines FEA code)")
    print("  ✓ Iterative quality review with automatic refinement")
    print(f"  ✓ Total estimated token usage: {ctx.estimated_tokens:,} tokens")

    return ctx


if __name__ == "__main__":
    main()
