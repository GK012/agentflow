"""
Analyst Agent — performs mathematical and physical analysis.

This agent takes the Planner's decomposition and performs the analytical
modeling: computing closed-form solutions, deriving formulas, calculating
stresses and deflections using engineering mechanics principles.
"""

import math
from agentflow.agents.base import BaseAgent
from agentflow.core.context import AgentMessage
from agentflow.core.messaging import Message, MessageType


class AnalystAgent(BaseAgent):
    """Performs mathematical analysis of engineering problems.

    Computes analytical solutions using classical mechanics:
    - Euler-Bernoulli beam theory for deflections
    - Stress analysis using bending moment and section modulus
    - Material property lookup and interpolation
    """

    agent_name = "AnalystAgent"
    role = "analysis"

    # Material database (SI units)
    MATERIALS = {
        "steel": {
            "E": 200e9,
            "nu": 0.3,
            "rho": 7850,
            "sigma_y": 250e6,
            "name": "Structural Steel (A36)",
        },
        "aluminum": {
            "E": 69e9,
            "nu": 0.33,
            "rho": 2700,
            "sigma_y": 276e6,
            "name": "Aluminum 6061-T6",
        },
        "titanium": {
            "E": 114e9,
            "nu": 0.34,
            "rho": 4430,
            "sigma_y": 880e6,
            "name": "Titanium Ti-6Al-4V",
        },
        "concrete": {
            "E": 30e9,
            "nu": 0.2,
            "rho": 2400,
            "sigma_y": 30e6,
            "name": "Concrete (C30)",
        },
    }

    def analyze(self, plan_msg: AgentMessage) -> AgentMessage:
        """Execute mathematical analysis based on the planner's decomposition.

        Args:
            plan_msg: The PlannerAgent's output message.

        Returns:
            AgentMessage with analytical results.
        """
        problem = self.ctx.problem_statement

        # ── Chain-of-thought reasoning ──
        reasoning = self._analytical_reasoning(problem)

        # ── Compute engineering parameters ──
        geom = self._extract_geometry(problem)
        material_name = self._identify_material(problem)
        material = self.MATERIALS.get(material_name, self.MATERIALS["steel"])
        loads = self._extract_loads(problem)

        # ── Analytical solution ──
        results = self._compute_analytical_solution(geom, material, loads)

        # Store in shared context
        self.ctx.shared_state["geometry"] = geom
        self.ctx.shared_state["material"] = material
        self.ctx.shared_state["loads"] = loads
        self.ctx.shared_state["analytical_results"] = results

        content = self._format_results(geom, material, loads, results)

        self.bus.send(
            Message(
                msg_type=MessageType.RESULT,
                sender=self.agent_name,
                receiver="Orchestrator",
                payload={"phase": "analysis_complete"},
            )
        )

        print(self._format_output("Mathematical Analysis Results", content))

        return self._make_message(
            content=content,
            reasoning=reasoning,
            data={
                "geometry": geom,
                "material": material,
                "loads": loads,
                "results": results,
            },
        )

    def _analytical_reasoning(self, problem: str) -> str:
        """Chain-of-thought reasoning for the analytical approach."""
        return """
1. BEAM THEORY SELECTION:
   For slender beams (L/d > 10), Euler-Bernoulli beam theory is appropriate.
   This assumes plane sections remain plane and neglects shear deformation.
   Governing ODE: EI·d⁴w/dx⁴ = q(x)

2. CANTILEVER BEAM SOLUTION:
   For a cantilever with tip load P:
   - Bending moment: M(x) = -P(L-x)
   - Deflection: δ(x) = (P·x²/(6EI))·(3L-x)
   - Max deflection at x=L: δ_max = PL³/(3EI)
   - Max stress at x=0: σ_max = M_max·y_max/I

3. CROSS-SECTION ANALYSIS:
   For rectangular section (b×h):
   - Area moment: I = b·h³/12
   - Section modulus: S = b·h²/6
   - Neutral axis at h/2

4. STRESS CALCULATION:
   σ_max = M_max / S = (P·L) / (b·h²/6) = 6PL/(b·h²)

5. DEFLECTION CALCULATION:
   δ_max = P·L³/(3·E·I) = P·L³/(3·E·b·h³/12) = 4PL³/(E·b·h³)

6. FACTOR OF SAFETY:
   FoS = σ_yield / σ_max (must be > 1.5 for static loading)
"""
        return reasoning.strip()

    def _extract_geometry(self, problem: str) -> dict:
        """Extract geometric parameters from problem description."""
        problem_lower = problem.lower()

        # Default geometry for demonstration
        geom = {
            "type": "cantilever_beam",
            "length": 2.0,  # m
            "width": 0.1,  # m
            "height": 0.2,  # m
            "cross_section": "rectangular",
        }

        # Try to extract from problem description
        if "2m" in problem or "2 m" in problem or "2000mm" in problem_lower:
            geom["length"] = 2.0
        elif "1m" in problem or "1 m" in problem:
            geom["length"] = 1.0
        elif "3m" in problem or "3 m" in problem:
            geom["length"] = 3.0

        # Cross-section
        if "0.1" in problem and "0.2" in problem:
            geom["width"] = 0.1
            geom["height"] = 0.2

        # Compute derived properties
        b, h = geom["width"], geom["height"]
        geom["area"] = b * h
        geom["I"] = b * h**3 / 12  # Area moment of inertia
        geom["S"] = b * h**2 / 6  # Section modulus

        return geom

    def _identify_material(self, problem: str) -> str:
        """Identify material from problem description."""
        p = problem.lower()
        if "steel" in p or "钢" in p:
            return "steel"
        elif "aluminum" in p or "aluminium" in p or "铝" in p:
            return "aluminum"
        elif "titanium" in p or "钛" in p:
            return "titanium"
        elif "concrete" in p or "混凝土" in p:
            return "concrete"
        return "steel"  # Default

    def _extract_loads(self, problem: str) -> dict:
        """Extract loading conditions."""
        problem_lower = problem.lower()
        loads = {"type": "point_load_at_tip", "magnitude": 5000.0}  # Default 5kN

        if "5kn" in problem_lower or "5 kn" in problem_lower or "5000n" in problem_lower:
            loads["magnitude"] = 5000.0
        elif "10kn" in problem_lower or "10 kn" in problem_lower:
            loads["magnitude"] = 10000.0

        return loads

    def _compute_analytical_solution(
        self, geom: dict, material: dict, loads: dict
    ) -> dict:
        """Compute analytical solution using Euler-Bernoulli beam theory."""
        L = geom["length"]
        E = material["E"]
        I = geom["I"]
        S = geom["S"]
        P = loads["magnitude"]

        # Maximum bending moment (at fixed end for cantilever)
        M_max = P * L

        # Maximum stress
        sigma_max = M_max / S

        # Maximum deflection (at tip for cantilever)
        delta_max = P * L**3 / (3 * E * I)

        # Factor of safety
        fos = material["sigma_y"] / sigma_max if sigma_max > 0 else float("inf")

        # Deflection at 25%, 50%, 75% of length
        positions = [0.25 * L, 0.5 * L, 0.75 * L, L]
        deflections = []
        for x in positions:
            delta_x = P * x**2 / (6 * E * I) * (3 * L - x)
            deflections.append({"x": x, "deflection": delta_x})

        # Bending moment distribution
        moments = [{"x": x, "M": P * (L - x)} for x in positions[:-1]]

        return {
            "M_max": M_max,
            "sigma_max": sigma_max,
            "delta_max": delta_max,
            "factor_of_safety": fos,
            "deflection_distribution": deflections,
            "moment_distribution": moments,
            "governing_equation": "δ(x) = P·x²/(6EI)·(3L-x)",
        }

    def _format_results(
        self, geom: dict, material: dict, loads: dict, results: dict
    ) -> str:
        """Format analytical results for display."""
        lines = [
            "ANALYTICAL SOLUTION SUMMARY",
            "",
            "─ Geometry ─",
            f"  Beam type    : Cantilever",
            f"  Length       : {geom['length']:.2f} m",
            f"  Cross-section: {geom['width']:.3f} × {geom['height']:.3f} m (rectangular)",
            f"  Area         : {geom['area']:.4f} m²",
            f"  Moment I     : {geom['I']:.4e} m⁴",
            f"  Section S    : {geom['S']:.4e} m³",
            "",
            "─ Material ─",
            f"  Material     : {material['name']}",
            f"  Young's E    : {material['E']:.4e} Pa ({material['E']/1e9:.1f} GPa)",
            f"  Poisson ν    : {material['nu']:.2f}",
            f"  Yield stress : {material['sigma_y']/1e6:.1f} MPa",
            "",
            "─ Loading ─",
            f"  Load type    : Point load at free end",
            f"  Magnitude    : {loads['magnitude']:.0f} N ({loads['magnitude']/1000:.1f} kN)",
            "",
            "─ Results (Euler-Bernoulli Beam Theory) ─",
            f"  Max bending moment  : {results['M_max']:.4e} N·m",
            f"  Max stress          : {results['sigma_max']/1e6:.4f} MPa",
            f"  Max deflection      : {results['delta_max']*1000:.4f} mm",
            f"  Factor of safety    : {results['factor_of_safety']:.2f}",
            "",
            "─ Deflection Distribution ─",
        ]
        for d in results["deflection_distribution"]:
            lines.append(
                f"  x={d['x']:.3f} m → δ={d['deflection']*1000:.4f} mm"
            )

        lines.append("")
        lines.append("─ Governing Equation ─")
        lines.append(f"  {results['governing_equation']}")

        return "\n".join(lines)

    def execute(self, *args, **kwargs) -> AgentMessage:
        return self.analyze(args[0] if args else None)
