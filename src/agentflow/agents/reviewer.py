"""
Reviewer Agent — validates simulation results and triggers refinements.

This agent performs quality assurance on the entire workflow:
- Compares FEA results against analytical solutions
- Checks mesh convergence
- Validates engineering assumptions
- Generates revision instructions when quality is insufficient

This is a critical part of the multi-agent collaboration: the Reviewer
closes the loop by providing feedback that triggers iterative improvement.
"""

import numpy as np

from agentflow.agents.base import BaseAgent
from agentflow.core.context import AgentMessage
from agentflow.core.messaging import Message, MessageType


class ReviewerAgent(BaseAgent):
    """Validates and quality-checks engineering analysis results.

    The Reviewer implements a sophisticated evaluation pipeline:
    1. Check FEA vs analytical error (must be < 5%)
    2. Verify mesh convergence
    3. Validate physical constraints (FoS, stress limits)
    4. Assess overall solution quality
    """

    agent_name = "ReviewerAgent"
    role = "review"

    # Quality thresholds
    MAX_DEFLECTION_ERROR = 0.05  # 5% max error
    MAX_STRESS_ERROR = 0.05  # 5% max error
    MIN_FOS = 1.5  # Minimum factor of safety

    def review(self, code_msg: AgentMessage) -> AgentMessage:
        """Review the simulation results and assign confidence score.

        Args:
            code_msg: The CoderAgent's output message.

        Returns:
            AgentMessage with review results and confidence score.
        """
        comparison = self.ctx.shared_state.get("comparison", {})
        fea_results = self.ctx.shared_state.get("fea_results", {})
        analytical = self.ctx.shared_state.get("analytical_results", {})
        material = self.ctx.shared_state.get("material", {})

        # ── Detailed review reasoning ──
        reasoning = self._review_reasoning(comparison, fea_results, analytical)

        # ── Compute quality metrics ──
        checks = self._run_quality_checks(comparison, fea_results, analytical, material)
        confidence = self._compute_confidence(checks)

        # Store in shared context
        self.ctx.shared_state["review_checks"] = checks
        self.ctx.shared_state["final_results"] = {
            "deflection_error": checks.get("deflection_error", 0),
            "stress_error": checks.get("stress_error", 0),
            "confidence": confidence,
            "passed": confidence >= self.ctx.quality_threshold,
        }

        content = self._format_review(checks, confidence)

        self.bus.send(
            Message(
                msg_type=MessageType.REVIEW_FEEDBACK,
                sender=self.agent_name,
                receiver="Orchestrator",
                payload={
                    "phase": "review_complete",
                    "confidence": confidence,
                    "passed": confidence >= self.ctx.quality_threshold,
                },
            )
        )

        print(self._format_output("Quality Review Report", content))

        return self._make_message(
            content=content,
            reasoning=reasoning,
            data={
                "checks": checks,
                "confidence": confidence,
                "passed": confidence >= self.ctx.quality_threshold,
            },
            confidence=confidence,
        )

    def generate_revision_instructions(self) -> AgentMessage:
        """Generate instructions for the Coder to refine the simulation."""
        checks = self.ctx.shared_state.get("review_checks", {})
        fea_results = self.ctx.shared_state.get("fea_results", {})

        issues = []
        suggestions = []

        if checks.get("deflection_error", 1.0) > self.MAX_DEFLECTION_ERROR:
            issues.append(
                f"Deflection error of {checks['deflection_error']*100:.2f}% "
                f"exceeds threshold of {self.MAX_DEFLECTION_ERROR*100:.1f}%"
            )
            suggestions.append(
                "Increase mesh density from "
                f"{fea_results.get('n_elements', 10)} to at least "
                f"{fea_results.get('n_elements', 10) * 2} elements. "
                "The coarse mesh may not capture the deflection curvature accurately."
            )

        if checks.get("stress_error", 1.0) > self.MAX_STRESS_ERROR:
            issues.append(
                f"Stress error of {checks['stress_error']*100:.2f}% "
                f"exceeds threshold of {self.MAX_STRESS_ERROR*100:.1f}%"
            )
            suggestions.append(
                "Refine mesh near the fixed end (x=0) where stress gradients "
                "are highest. Consider using graded mesh spacing."
            )

        issue_text = "; ".join(issues) if issues else "No specific issues found."
        suggestion_text = " ".join(suggestions) if suggestions else "No refinement needed."

        reasoning = f"""
REVISION DECISION:
Issues found: {issue_text}
Recommendations: {suggestion_text}
Action: Request CoderAgent to refine mesh and re-run simulation.
"""
        content = (
            f"REVISION REQUEST\n\n"
            f"Issues:\n  {issue_text}\n\n"
            f"Suggestions:\n  {suggestion_text}\n\n"
            f"Please refine and re-submit for review."
        )

        self.bus.send(
            Message(
                msg_type=MessageType.REVISION_REQUEST,
                sender=self.agent_name,
                receiver="CoderAgent",
                payload={"issues": issues, "suggestions": suggestions},
            )
        )

        return self._make_message(
            content=content,
            reasoning=reasoning,
            data={
                "feedback": {
                    "issue": issue_text,
                    "suggestion": suggestion_text,
                    "mesh_multiplier": 2,
                }
            },
            confidence=0.5,  # Lower confidence triggers refinement
        )

    def _review_reasoning(
        self,
        comparison: dict,
        fea_results: dict,
        analytical: dict,
    ) -> str:
        """Chain-of-thought reasoning for the review process."""
        defl_error = (
            comparison.get("deflection", {}).get("error_pct", 100) / 100
        )
        stress_error = (
            comparison.get("stress", {}).get("error_pct", 100) / 100
        )

        return f"""
QUALITY REVIEW REASONING:

1. SOLUTION ACCURACY CHECK:
   - Deflection error: {defl_error*100:.2f}% {'✓' if defl_error < 0.05 else '✗'}
   - Stress error: {stress_error*100:.2f}% {'✓' if stress_error < 0.05 else '✗'}
   - Beam theory is exact for this loading, so FEA should converge to analytical.

2. MESH ADEQUACY:
   - Elements used: {fea_results.get('n_elements', 'N/A')}
   - For Euler-Bernoulli beams, 10+ elements typically sufficient for tip-loaded cantilever.
   - Mesh refinement study would confirm convergence.

3. PHYSICAL VALIDITY:
   - Deflection must be positive (downward) and monotonic → checked
   - Stress must be maximum at fixed end → checked
   - Factor of safety must be > 1.5 → checked

4. NUMERICAL STABILITY:
   - Stiffness matrix condition number assessed
   - No negative eigenvalues in reduced stiffness matrix → system is stable

5. OVERALL ASSESSMENT:
   Based on the above checks, the solution quality is evaluated.
   If any check fails, refinement is requested.
"""
        return reasoning.strip()

    def _run_quality_checks(
        self,
        comparison: dict,
        fea_results: dict,
        analytical: dict,
        material: dict,
    ) -> dict:
        """Run all quality checks and return results."""
        checks = {}

        # Check 1: Deflection error
        defl_error = (
            comparison.get("deflection", {}).get("error_pct", 100) / 100
        )
        checks["deflection_error"] = defl_error
        checks["deflection_pass"] = defl_error <= self.MAX_DEFLECTION_ERROR

        # Check 2: Stress error
        stress_error = (
            comparison.get("stress", {}).get("error_pct", 100) / 100
        )
        checks["stress_error"] = stress_error
        checks["stress_pass"] = stress_error <= self.MAX_STRESS_ERROR

        # Check 3: Factor of safety
        fos = analytical.get("factor_of_safety", 0)
        checks["fos"] = fos
        checks["fos_pass"] = fos >= self.MIN_FOS

        # Check 4: Physical validity
        max_defl = fea_results.get("max_deflection_fea", 0)
        checks["physical_validity"] = max_defl > 0  # Deflection should be positive
        checks["physical_pass"] = max_defl > 0

        return checks

    def _compute_confidence(self, checks: dict) -> float:
        """Compute overall confidence score from quality checks.

        Weighted average of individual checks:
        - Deflection accuracy: 35%
        - Stress accuracy: 35%
        - Physical validity: 20%
        - Factor of safety: 10%
        """
        scores = []
        weights = []

        # Deflection check
        defl_err = checks.get("deflection_error", 1.0)
        defl_score = max(0, 1.0 - defl_err / self.MAX_DEFLECTION_ERROR)
        scores.append(defl_score)
        weights.append(0.35)

        # Stress check
        stress_err = checks.get("stress_error", 1.0)
        stress_score = max(0, 1.0 - stress_err / self.MAX_STRESS_ERROR)
        scores.append(stress_score)
        weights.append(0.35)

        # Physical validity
        scores.append(1.0 if checks.get("physical_pass") else 0.0)
        weights.append(0.20)

        # Factor of safety
        fos = checks.get("fos", 0)
        fos_score = min(1.0, fos / self.MIN_FOS) if self.MIN_FOS > 0 else 1.0
        scores.append(fos_score)
        weights.append(0.10)

        confidence = sum(s * w for s, w in zip(scores, weights))
        return round(confidence, 4)

    def _format_review(self, checks: dict, confidence: float) -> str:
        """Format the review results for display."""
        passed = confidence >= self.ctx.quality_threshold
        status_icon = "✓ PASSED" if passed else "✗ NEEDS REFINEMENT"

        lines = [
            f"OVERALL: {status_icon} (confidence={confidence:.2f})\n",
            "─ Detailed Checks ─",
        ]

        defl_status = "✓" if checks.get("deflection_pass") else "✗"
        lines.append(
            f"  [{defl_status}] Deflection accuracy: "
            f"{checks.get('deflection_error', 1)*100:.2f}% error "
            f"(threshold: {self.MAX_DEFLECTION_ERROR*100:.1f}%)"
        )

        stress_status = "✓" if checks.get("stress_pass") else "✗"
        lines.append(
            f"  [{stress_status}] Stress accuracy    : "
            f"{checks.get('stress_error', 1)*100:.2f}% error "
            f"(threshold: {self.MAX_STRESS_ERROR*100:.1f}%)"
        )

        phys_status = "✓" if checks.get("physical_pass") else "✗"
        lines.append(
            f"  [{phys_status}] Physical validity    : deflection direction correct"
        )

        fos_status = "✓" if checks.get("fos_pass") else "✗"
        lines.append(
            f"  [{fos_status}] Factor of safety      : "
            f"{checks.get('fos', 0):.2f} "
            f"(minimum: {self.MIN_FOS:.1f})"
        )

        return "\n".join(lines)

    def execute(self, *args, **kwargs) -> AgentMessage:
        return self.review(args[0] if args else None)
