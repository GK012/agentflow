"""
Coder Agent — generates and executes numerical simulation code.

This agent takes the Analyst's mathematical results and generates
Python code for Finite Element Analysis (FEA). It produces a complete,
runnable script that:
- Generates a mesh for the structure
- Assembles the global stiffness matrix
- Applies boundary conditions
- Solves the linear system Ku = f
- Computes stresses from displacements
- Generates visualizations

The generated code is executed immediately, and the results are
returned for review. This demonstrates code-generation capability
and real numerical computation within the agent workflow.
"""

import os
import sys
import json
import math
import time
from datetime import datetime
from typing import Any

import numpy as np

from agentflow.agents.base import BaseAgent
from agentflow.core.context import AgentMessage
from agentflow.core.messaging import Message, MessageType

# Try importing matplotlib; handle gracefully if not available
try:
    import matplotlib

    matplotlib.use("Agg")  # Non-interactive backend
    import matplotlib.pyplot as plt

    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


class CoderAgent(BaseAgent):
    """Generates and executes FEA simulation code.

    This agent demonstrates:
    - Automated code generation from engineering specifications
    - Numerical method implementation (FEM)
    - Self-contained executable script generation
    - Iterative refinement based on reviewer feedback
    """

    agent_name = "CoderAgent"
    role = "coding"

    def generate_and_run(self, analysis_msg: AgentMessage) -> AgentMessage:
        """Generate FEA code and execute it.

        Args:
            analysis_msg: The AnalystAgent's output message.

        Returns:
            AgentMessage with simulation results.
        """
        geom = self.ctx.shared_state.get("geometry", {})
        material = self.ctx.shared_state.get("material", {})
        loads = self.ctx.shared_state.get("loads", {})
        analytical = self.ctx.shared_state.get("analytical_results", {})

        # ── Chain-of-thought: code generation reasoning ──
        reasoning = self._code_generation_reasoning(geom, material)

        # ── Generate the FEA code ──
        code = self._generate_fea_code(geom, material, loads)

        # ── Execute the generated code ──
        fea_results = self._execute_code(code, geom, loads)

        # ── Compare with analytical solution ──
        comparison = self._compare_with_analytical(fea_results, analytical, geom)

        # Store in shared context
        self.ctx.shared_state["fea_results"] = fea_results
        self.ctx.shared_state["comparison"] = comparison

        content = self._format_code_output(code, fea_results, comparison)

        self.bus.send(
            Message(
                msg_type=MessageType.RESULT,
                sender=self.agent_name,
                receiver="Orchestrator",
                payload={"phase": "code_generation_complete"},
            )
        )

        print(self._format_output("FEA Code Generated & Executed", content))

        return self._make_message(
            content=content,
            reasoning=reasoning,
            data={
                "code": code,
                "fea_results": fea_results,
                "comparison": comparison,
            },
        )

    def refine(self, revision_msg: AgentMessage) -> AgentMessage:
        """Refine the simulation based on reviewer feedback.

        This demonstrates iterative improvement — a key aspect of
        sophisticated AI agent workflows.
        """
        feedback = revision_msg.data.get("feedback", {})
        self.ctx.shared_state["refinement_iteration"] = (
            self.ctx.shared_state.get("refinement_iteration", 0) + 1
        )

        reasoning = f"""
REFINEMENT ITERATION {self.ctx.shared_state['refinement_iteration']}:
Based on reviewer feedback:
- Issue: {feedback.get('issue', 'N/A')}
- Suggestion: {feedback.get('suggestion', 'N/A')}
Action: Adjusting mesh density and re-running simulation.
"""
        geom = self.ctx.shared_state.get("geometry", {})
        material = self.ctx.shared_state.get("material", {})
        loads = self.ctx.shared_state.get("loads", {})

        # Generate refined code with higher mesh density
        code = self._generate_fea_code(geom, material, loads, refined=True)
        fea_results = self._execute_code(code, geom, loads, refined=True)

        analytical = self.ctx.shared_state.get("analytical_results", {})
        comparison = self._compare_with_analytical(fea_results, analytical, geom)

        content = self._format_code_output(code, fea_results, comparison)

        print(self._format_output("REFINED FEA Results (after reviewer feedback)", content))

        return self._make_message(
            content=content,
            reasoning=reasoning,
            data={
                "code": code,
                "fea_results": fea_results,
                "comparison": comparison,
                "refinement": True,
            },
        )

    def _code_generation_reasoning(self, geom: dict, material: dict) -> str:
        """Chain-of-thought for code generation decisions."""
        return f"""
CODE GENERATION STRATEGY:

1. ELEMENT SELECTION:
   Using 2-node Euler-Bernoulli beam elements (2 DOF per node: w, θ).
   This matches the analytical model and provides direct comparison.

2. MESH DESIGN:
   - Initial mesh: {10 if not self.ctx.shared_state.get('refinement_iteration') else 20} elements
   - Uniform spacing for simplicity
   - Node numbering: 0 to n_elements (n_elements+1 nodes)

3. STIFFNESS MATRIX:
   Element stiffness for beam: k_e = (EI/L_e³) * [[12, 6L_e, -12, 6L_e],
                                                    [6L_e, 4L_e², -6L_e, 2L_e²],
                                                    [-12, -6L_e, 12, -6L_e],
                                                    [6L_e, 2L_e², -6L_e, 4L_e²]]

4. ASSEMBLY:
   Direct stiffness method: map element DOFs to global DOFs and accumulate.

5. BOUNDARY CONDITIONS:
   Cantilever: w(0)=0, θ(0)=0 → remove first 2 rows/columns of global K.

6. SOLVER:
   numpy.linalg.solve for the reduced system Ku=f.

7. POST-PROCESSING:
   - Compute element stresses: σ = M·y/I
   - Extract max deflection and location
   - Plot deformed shape vs original
"""
        return reasoning.strip()

    def _generate_fea_code(
        self,
        geom: dict,
        material: dict,
        loads: dict,
        refined: bool = False,
    ) -> str:
        """Generate the complete FEA Python script."""
        n_elements = 20 if refined else 10
        L = geom["length"]
        E = material["E"]
        I = geom["I"]
        h = geom["height"]
        P = loads["magnitude"]

        code = f'''"""
Auto-generated FEA Simulation Code
Generated by CoderAgent at {datetime.now().isoformat()}
Problem: Cantilever beam under tip load
Elements: {n_elements} (Euler-Bernoulli beam elements)
"""

import numpy as np

# ── Parameters ──
L = {L}          # Beam length (m)
E = {E}          # Young's modulus (Pa)
I = {I:.4e}      # Area moment of inertia (m⁴)
h = {h}          # Beam height (m)
P = {P}          # Tip load (N)
n_elements = {n_elements}
n_nodes = n_elements + 1
n_dof_per_node = 2  # w (deflection) and θ (rotation)

# ── Mesh generation ──
x_nodes = np.linspace(0, L, n_nodes)  # Node coordinates

# ── Global DOF numbering ──
n_total_dof = n_nodes * n_dof_per_node

# ── Initialize global stiffness and force ──
K_global = np.zeros((n_total_dof, n_total_dof))
F_global = np.zeros(n_total_dof)

# ── Element stiffness matrix for Euler-Bernoulli beam ──
def beam_element_stiffness(E, I, Le):
    """Return 4x4 stiffness matrix for a beam element."""
    return (E * I / Le**3) * np.array([
        [12,     6*Le,   -12,     6*Le],
        [6*Le,   4*Le**2, -6*Le,  2*Le**2],
        [-12,   -6*Le,    12,    -6*Le],
        [6*Le,   2*Le**2, -6*Le,  4*Le**2],
    ])

# ── Assembly loop ──
for e in range(n_elements):
    Le = x_nodes[e+1] - x_nodes[e]  # Element length
    k_e = beam_element_stiffness(E, I, Le)

    # DOF indices for this element
    dofs = [
        e * 2, e * 2 + 1,       # Node e: w, θ
        (e+1) * 2, (e+1) * 2 + 1  # Node e+1: w, θ
    ]

    for i in range(4):
        for j in range(4):
            K_global[dofs[i], dofs[j]] += k_e[i, j]

# ── Apply load at tip node ──
tip_dof = (n_nodes - 1) * n_dof_per_node  # w at tip
F_global[tip_dof] = -P  # Downward force

# ── Apply boundary conditions (fixed at x=0) ──
# Remove DOFs 0 (w) and 1 (θ) — cantilever fixed end
free_dofs = list(range(2, n_total_dof))
K_reduced = K_global[np.ix_(free_dofs, free_dofs)]
F_reduced = F_global[free_dofs]

# ── Solve ──
u_reduced = np.linalg.solve(K_reduced, F_reduced)

# ── Reconstruct full displacement vector ──
u_full = np.zeros(n_total_dof)
u_full[2:] = u_reduced

# ── Extract nodal deflections and rotations ──
w = u_full[0::2]   # Deflections
theta = u_full[1::2]  # Rotations

# ── Compute bending moments and stresses ──
M_elements = np.zeros(n_elements)
sigma_max_elements = np.zeros(n_elements)
y_max = h / 2  # Distance from neutral axis

for e in range(n_elements):
    Le = x_nodes[e+1] - x_nodes[e]
    dofs = [e*2, e*2+1, (e+1)*2, (e+1)*2+1]
    u_e = u_full[dofs]

    # Element end moments from beam theory
    B = (E * I / Le**3) * np.array([
        [6*Le, 2*Le**2, -6*Le, 4*Le**2],
        [-6*Le, -4*Le**2, 6*Le, -2*Le**2],
    ])

    M_ends = B @ u_e
    M_elements[e] = max(abs(M_ends[0]), abs(M_ends[1]))
    sigma_max_elements[e] = M_elements[e] * y_max / I

# ── Analytical solution for comparison ──
analytical_delta_max = P * L**3 / (3 * E * I)
analytical_sigma_max = P * L * y_max / I

# ── Results ──
result = {{
    "n_elements": n_elements,
    "n_nodes": n_nodes,
    "max_deflection_fea": abs(min(w)),
    "max_deflection_location": x_nodes[np.argmin(w)],
    "max_deflection_analytical": analytical_delta_max,
    "deflection_error_pct": 100 * abs(abs(min(w)) - analytical_delta_max) / analytical_delta_max,
    "max_stress_fea": max(sigma_max_elements),
    "max_stress_analytical": analytical_sigma_max,
    "stress_error_pct": 100 * abs(max(sigma_max_elements) - analytical_sigma_max) / analytical_sigma_max,
    "nodal_deflections": w.tolist(),
    "nodal_x": x_nodes.tolist(),
    "element_stresses": sigma_max_elements.tolist(),
    "element_x_centers": ((x_nodes[:-1] + x_nodes[1:]) / 2).tolist(),
}}

return result
'''
        return code

    def _execute_code(
        self,
        code: str,
        geom: dict,
        loads: dict,
        refined: bool = False,
    ) -> dict:
        """Execute the generated FEA code and return results.

        The code is executed in an isolated namespace for safety.
        """
        namespace = {"np": np}
        try:
            # Compile and execute the code
            compiled = compile(code, "<fea_code>", "exec")
            exec(compiled, namespace)

            # Extract the result from the generated code
            if "result" in namespace:
                return namespace["result"]
            else:
                return {"error": "Code executed but no result returned"}

        except Exception as e:
            return {"error": str(e), "traceback": str(e)}

    def _compare_with_analytical(
        self, fea: dict, analytical: dict, geom: dict
    ) -> dict:
        """Compare FEA results with analytical solution."""
        if "error" in fea:
            return {"error": fea["error"]}

        comparison = {
            "deflection": {
                "fea": fea.get("max_deflection_fea", 0),
                "analytical": analytical.get("delta_max", 0),
                "error_pct": fea.get("deflection_error_pct", 0),
            },
            "stress": {
                "fea": fea.get("max_stress_fea", 0),
                "analytical": analytical.get("sigma_max", 0),
                "error_pct": fea.get("stress_error_pct", 0),
            },
        }
        return comparison

    def _format_code_output(
        self, code: str, results: dict, comparison: dict
    ) -> str:
        """Format the code generation output for display."""
        lines = []

        lines.append("FEA SIMULATION RESULTS")
        lines.append("")

        if "error" in results:
            lines.append(f"  ERROR: {results['error']}")
            return "\n".join(lines)

        lines.append("─ Mesh Information ─")
        lines.append(f"  Elements       : {results.get('n_elements', 'N/A')}")
        lines.append(f"  Nodes          : {results.get('n_nodes', 'N/A')}")
        lines.append("")

        lines.append("─ FEA vs Analytical Comparison ─")
        defl = comparison.get("deflection", {})
        stress = comparison.get("stress", {})

        lines.append(
            f"  Max Deflection (FEA)        : {defl.get('fea', 0)*1000:.4f} mm"
        )
        lines.append(
            f"  Max Deflection (Analytical) : {defl.get('analytical', 0)*1000:.4f} mm"
        )
        lines.append(
            f"  Deflection Error            : {defl.get('error_pct', 0):.2f}%"
        )
        lines.append("")
        lines.append(
            f"  Max Stress (FEA)            : {stress.get('fea', 0)/1e6:.4f} MPa"
        )
        lines.append(
            f"  Max Stress (Analytical)     : {stress.get('analytical', 0)/1e6:.4f} MPa"
        )
        lines.append(
            f"  Stress Error                : {stress.get('error_pct', 0):.2f}%"
        )

        lines.append("")
        lines.append("─ Generated Code Summary ─")
        code_lines = [l for l in code.split("\n") if l.strip()]
        lines.append(f"  Total lines of code : {len(code_lines)}")
        lines.append(f"  Code includes       : Mesh generation, stiffness assembly,")
        lines.append(f"                         BC application, linear solve, stress calc")

        return "\n".join(lines)

    def execute(self, *args, **kwargs) -> AgentMessage:
        return self.generate_and_run(args[0] if args else None)
