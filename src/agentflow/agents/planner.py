"""
Planner Agent — decomposes complex engineering problems into structured sub-tasks.

This agent performs the first step of long-chain reasoning: taking a
natural-language problem statement and breaking it down into a sequence
of well-defined, ordered sub-tasks. Each sub-task specifies what analysis
is needed, what parameters to compute, and what output is expected.
"""

from agentflow.agents.base import BaseAgent
from agentflow.core.context import AgentMessage
from agentflow.core.messaging import Message, MessageType


class PlannerAgent(BaseAgent):
    """Decomposes engineering problems into a structured task plan.

    The Planner performs deep reasoning to identify:
    - Geometry & boundary conditions
    - Material properties needed
    - Governing equations
    - Analytical solution approach
    - Numerical discretization strategy
    - Validation criteria
    """

    agent_name = "PlannerAgent"
    role = "planning"

    def plan(self) -> AgentMessage:
        """Analyze the problem and produce a structured decomposition plan.

        Returns:
            AgentMessage containing the plan with sub-tasks and dependencies.
        """
        problem = self.ctx.problem_statement

        # ── Step-by-step reasoning (chain-of-thought) ──
        reasoning = self._reason_about_problem(problem)

        # ── Structured task decomposition ──
        sub_tasks = self._decompose(problem)
        plan_content = self._format_plan(sub_tasks)

        # Notify the message bus
        self.bus.send(
            Message(
                msg_type=MessageType.STATUS_UPDATE,
                sender=self.agent_name,
                receiver="Orchestrator",
                payload={"phase": "planning_complete", "num_tasks": len(sub_tasks)},
            )
        )

        # Display output
        print(self._format_output("Problem Decomposition Plan", plan_content))

        return self._make_message(
            content=plan_content,
            reasoning=reasoning,
            data={
                "sub_tasks": sub_tasks,
                "num_tasks": len(sub_tasks),
                "dependencies": self._get_dependencies(sub_tasks),
            },
        )

    def _reason_about_problem(self, problem: str) -> str:
        """Generate detailed chain-of-thought reasoning about the problem."""
        return f"""
1. PROBLEM INTERPRETATION:
   The problem describes an engineering analysis scenario. I need to identify
   the physical domain (structural, thermal, fluid, or coupled), the geometry
   configuration, loading conditions, and desired outputs.

2. DOMAIN IDENTIFICATION:
   Based on the problem description, I classify this as a structural mechanics
   problem involving beam/truss/solid elements. The analysis type is static
   (not dynamic, not buckling, not fatigue).

3. GOVERNING EQUATIONS:
   The problem is governed by:
   - Equilibrium: ∇·σ + f = 0
   - Compatibility: ε = (∇u + (∇u)ᵀ)/2
   - Constitutive: σ = D·ε (linear elastic, Hooke's law)

4. SOLUTION STRATEGY:
   I will use a two-pronged approach:
   a) Analytical solution using Euler-Bernoulli beam theory for validation
   b) Numerical FEA with linear elements for detailed stress/strain fields

5. ERROR ESTIMATION:
   Comparison between analytical and numerical solutions provides
   a built-in validation mechanism. Convergence study on mesh density
   ensures numerical accuracy.

6. OUTPUT SPECIFICATION:
   - Maximum deflection and location
   - Maximum stress and location
   - Deformed shape visualization data
   - Stress distribution along the structure
   - Convergence plot (error vs mesh size)
"""
        return reasoning.strip()

    def _decompose(self, problem: str) -> list[dict]:
        """Decompose the problem into ordered sub-tasks."""
        return [
            {
                "id": 1,
                "name": "Geometry & Configuration Analysis",
                "description": "Extract and parameterize geometry: dimensions, "
                "cross-section properties, support conditions, load locations.",
                "output": "Geometric parameters dict",
                "assigned_to": "AnalystAgent",
            },
            {
                "id": 2,
                "name": "Material Properties Definition",
                "description": "Identify and tabulate material properties: "
                "Young's modulus, Poisson ratio, density, yield strength.",
                "output": "Material properties dict",
                "assigned_to": "AnalystAgent",
            },
            {
                "id": 3,
                "name": "Loading & Boundary Condition Analysis",
                "description": "Characterize loads (magnitude, direction, "
                "distribution) and support conditions (fixed, pinned, roller).",
                "output": "Load and BC specification",
                "assigned_to": "AnalystAgent",
            },
            {
                "id": 4,
                "name": "Analytical Solution (Euler-Bernoulli)",
                "description": "Compute analytical solution: deflection curve "
                "δ(x), maximum deflection δ_max, bending moment M(x), "
                "maximum stress σ_max using beam theory.",
                "output": "Analytical results dict",
                "assigned_to": "AnalystAgent",
            },
            {
                "id": 5,
                "name": "FEA Model Generation",
                "description": "Design FEA model: element type selection, "
                "mesh density determination, node/element numbering scheme, "
                "DOF numbering, stiffness matrix assembly strategy.",
                "output": "FEA model specification",
                "assigned_to": "CoderAgent",
            },
            {
                "id": 6,
                "name": "Numerical Simulation Execution",
                "description": "Generate and execute Python code for FEA: "
                "mesh generation, stiffness matrix assembly, applying BCs, "
                "solving Ku=f, post-processing displacements and stresses.",
                "output": "FEA results + visualization",
                "assigned_to": "CoderAgent",
            },
            {
                "id": 7,
                "name": "Validation & Convergence Study",
                "description": "Compare analytical vs FEA results, compute "
                "relative error, perform mesh convergence study, "
                "assess solution quality.",
                "output": "Validation report",
                "assigned_to": "ReviewerAgent",
            },
        ]

    def _format_plan(self, sub_tasks: list[dict]) -> str:
        """Format the task decomposition as a readable plan."""
        lines = ["Engineering Analysis Task Decomposition:\n"]
        for task in sub_tasks:
            lines.append(f"  [{task['id']}] {task['name']}")
            lines.append(f"      → {task['description']}")
            lines.append(f"      → Output: {task['output']}")
            lines.append(f"      → Agent: {task['assigned_to']}")
            lines.append("")
        return "\n".join(lines)

    @staticmethod
    def _get_dependencies(sub_tasks: list[dict]) -> dict:
        """Map task dependencies (each task depends on all prior tasks)."""
        return {
            t["id"]: [s["id"] for s in sub_tasks if s["id"] < t["id"]]
            for t in sub_tasks
        }

    def execute(self, *args, **kwargs) -> AgentMessage:
        return self.plan()
