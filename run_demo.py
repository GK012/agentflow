#!/usr/bin/env python3
"""
AgentFlow Demo Runner

This script runs the complete AgentFlow multi-agent engineering analysis
workflow and saves the full terminal output to a results file.

Usage:
    python run_demo.py              # Run beam deflection demo
    python run_demo.py --problem 2  # Run truss FEA demo
    python run_demo.py --output results/my_run.txt
"""

import sys
import os
import io
from datetime import datetime

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(project_root, "src"))

try:
    from agentflow.core.orchestrator import Orchestrator
    from agentflow.utils.reporting import generate_report, generate_token_usage_chart
except ImportError as e:
    print(f"Error importing AgentFlow: {e}")
    print("Make sure numpy is installed: pip install numpy")
    sys.exit(1)


PROBLEMS = {
    1: (
        "Cantilever Beam Deflection",
        "Analyze a 2m steel cantilever beam with rectangular cross-section "
        "(0.1m width × 0.2m height) under a 5kN downward concentrated load "
        "at the free end. Determine the maximum deflection, maximum bending "
        "stress, and factor of safety. Compare analytical Euler-Bernoulli "
        "beam theory results with Finite Element Analysis. Verify mesh "
        "convergence and validate solution accuracy."
    ),
    2: (
        "Truss Structure FEA",
        "Analyze a 2D steel truss bridge structure with 5 nodes and 7 members "
        "under a 10kN load at the center bottom node. The truss is supported "
        "by pinned supports at both bottom corner nodes. Each member has a "
        "cross-sectional area of 0.001 m². Determine member forces, support "
        "reactions, and maximum displacement. Use both method of joints "
        "(analytical) and direct stiffness FEA method (numerical)."
    ),
}


def main():
    # Parse arguments
    problem_num = 1
    output_file = None

    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--problem" and i + 1 < len(args):
            problem_num = int(args[i + 1])
            i += 2
        elif args[i] == "--output" and i + 1 < len(args):
            output_file = args[i + 1]
            i += 2
        else:
            i += 1

    if problem_num not in PROBLEMS:
        print(f"Invalid problem number: {problem_num}")
        print(f"Available: {list(PROBLEMS.keys())}")
        sys.exit(1)

    title, problem = PROBLEMS[problem_num]

    # Setup output capture
    captured = io.StringIO()
    original_stdout = sys.stdout

    class TeeOutput:
        def __init__(self, *outputs):
            self.outputs = outputs

        def write(self, s):
            for out in self.outputs:
                out.write(s)

        def flush(self):
            for out in self.outputs:
                out.flush()

    tee = TeeOutput(original_stdout, captured)
    sys.stdout = tee

    # Run workflow
    print("=" * 70)
    print(f"  AgentFlow Demo — {title}")
    print(f"  Started at: {datetime.now().isoformat()}")
    print("=" * 70)
    print()
    print("  Workflow Architecture:")
    print("    1. PlannerAgent  → Problem decomposition (7 sub-tasks)")
    print("    2. AnalystAgent  → Mathematical & physical modeling")
    print("    3. CoderAgent    → FEA code generation & execution")
    print("    4. ReviewerAgent → Quality validation & refinement")
    print("    5. Orchestrator  → Full pipeline coordination")
    print()

    orchestrator = Orchestrator(verbose=True)
    ctx = orchestrator.run(problem)

    # Generate report
    report_path = generate_report(ctx, output_dir="results")
    print()
    print(generate_token_usage_chart(ctx))

    # Restore stdout
    sys.stdout = original_stdout

    # Save captured output
    if output_file:
        save_path = output_file
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        save_path = f"results/run_{ctx.workflow_id}_{timestamp}.txt"

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    with open(save_path, "w", encoding="utf-8") as f:
        f.write(captured.getvalue())

    print(f"\n✓ Output saved to: {save_path}")
    print(f"✓ JSON report saved to: results/report_{ctx.workflow_id}.json")
    print(f"\nWorkflow complete! Estimated tokens consumed: {ctx.estimated_tokens:,}")


if __name__ == "__main__":
    main()
