"""
Multi-Agent Startup Accelerator Workflow

Run:
    python workflow.py "AI-powered inventory management for small retailers"

The demo is intentionally dependency-free.
It uses deterministic "agent" logic so it works without API keys.

The architecture can later replace Agent.generate() with an LLM call.
"""

from __future__ import annotations

import json
import sys
import time
import uuid
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Logging / traceability
# ---------------------------------------------------------------------------

class WorkflowLogger:
    """
    Append-only JSONL logger.

    Each event contains:
      - workflow_id
      - timestamp
      - agent
      - event
      - input/output summaries
      - iteration

    This gives us an inexpensive local equivalent of a trace system.
    """

    def __init__(self, path: str = "logs/workflow.jsonl"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def log(
        self,
        workflow_id: str,
        agent: str,
        event: str,
        data: dict[str, Any],
        iteration: int = 0,
    ) -> None:
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "workflow_id": workflow_id,
            "agent": agent,
            "event": event,
            "iteration": iteration,
            "data": data,
        }

        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------------------
# Shared artifacts
# ---------------------------------------------------------------------------

@dataclass
class Artifact:
    name: str
    producer: str
    content: dict[str, Any]
    created_at: str
    artifact_id: str

    @classmethod
    def create(
        cls,
        name: str,
        producer: str,
        content: dict[str, Any],
    ) -> "Artifact":
        return cls(
            name=name,
            producer=producer,
            content=content,
            created_at=datetime.now(timezone.utc).isoformat(),
            artifact_id=str(uuid.uuid4()),
        )


# ---------------------------------------------------------------------------
# Base agent
# ---------------------------------------------------------------------------

class Agent:
    name = "base"

    def __init__(self, logger: WorkflowLogger, workflow_id: str):
        self.logger = logger
        self.workflow_id = workflow_id

    def log(
        self,
        event: str,
        data: dict[str, Any],
        iteration: int = 0,
    ) -> None:
        self.logger.log(
            self.workflow_id,
            self.name,
            event,
            data,
            iteration,
        )


# ---------------------------------------------------------------------------
# Agent 1 — Market Researcher
# ---------------------------------------------------------------------------

class MarketResearcher(Agent):
    name = "market_researcher"

    def run(self, domain: str, iteration: int = 0) -> Artifact:
        self.log(
            "agent_started",
            {"domain": domain},
            iteration,
        )

        # In production, this section would call web/search/research tools.
        artifact = Artifact.create(
            name="market_research",
            producer=self.name,
            content={
                "domain": domain,
                "target_customers": [
                    f"Early adopters in the {domain} market",
                    "SMB and mid-market buyers",
                    "Technology-forward operators",
                ],
                "core_problem": (
                    f"Customers in {domain} often face fragmented workflows, "
                    "poor visibility, manual processes, and expensive "
                    "decision-making."
                ),
                "customer_pains": [
                    "Manual and repetitive operational work",
                    "Limited real-time visibility",
                    "Expensive mistakes",
                    "Disconnected tools",
                    "Difficulty scaling existing processes",
                ],
                "market_drivers": [
                    "AI adoption",
                    "Automation",
                    "Demand for operational efficiency",
                    "Increasing software penetration",
                ],
                "competitive_categories": [
                    "Traditional software vendors",
                    "Consultancies",
                    "Internal spreadsheets and workflows",
                    "Horizontal AI/automation platforms",
                ],
                "research_confidence": "medium",
                "research_note": (
                    "Demo data is synthetic. A production researcher would "
                    "replace these assumptions with sourced evidence."
                ),
            },
        )

        self.log(
            "artifact_created",
            {
                "artifact_id": artifact.artifact_id,
                "artifact": artifact.content,
            },
            iteration,
        )

        return artifact


# ---------------------------------------------------------------------------
# Agent 2 — Strategy Agent
# ---------------------------------------------------------------------------

class StrategyAgent(Agent):
    name = "strategy_agent"

    def run(
        self,
        domain: str,
        research: Artifact,
        iteration: int = 0,
        previous_critique: Artifact | None = None,
    ) -> Artifact:

        self.log(
            "agent_started",
            {
                "domain": domain,
                "research_artifact_id": research.artifact_id,
                "previous_critique_id": (
                    previous_critique.artifact_id
                    if previous_critique
                    else None
                ),
            },
            iteration,
        )

        critique_adjustment = []

        if previous_critique:
            critique_adjustment = previous_critique.content.get(
                "required_changes",
                [],
            )

        artifact = Artifact.create(
            name="startup_strategy",
            producer=self.name,
            content={
                "startup_concept": (
                    f"An AI-native platform that automates high-value "
                    f"workflows for organizations operating in {domain}."
                ),
                "ideal_customer_profile": (
                    f"Operations leaders and business owners in {domain} "
                    "who have repetitive workflows and measurable "
                    "operational costs."
                ),
                "value_proposition": (
                    "Reduce manual work, surface actionable insights, "
                    "and automate operational decisions from one system."
                ),
                "business_model": {
                    "type": "B2B SaaS",
                    "pricing": "Subscription based on usage, seats, or workflow volume",
                    "expansion": "Additional workflows and enterprise features",
                },
                "go_to_market": [
                    "Founder-led sales",
                    "Pilot with design partners",
                    "Demonstrable ROI case studies",
                    "Land-and-expand",
                    "Channel partnerships",
                ],
                "competitive_moat": [
                    "Proprietary workflow data",
                    "Deep domain integrations",
                    "Feedback loops from customer operations",
                    "Workflow-specific AI models and automation",
                ],
                "key_metrics": [
                    "Annual recurring revenue",
                    "Customer acquisition cost",
                    "Net revenue retention",
                    "Time/cost saved per customer",
                    "Workflow automation rate",
                ],
                "risks": [
                    "Long enterprise sales cycles",
                    "Integration complexity",
                    "AI accuracy and trust",
                    "Competitive pressure from horizontal platforms",
                ],
                "changes_from_critic": critique_adjustment,
            },
        )

        self.log(
            "artifact_created",
            {
                "artifact_id": artifact.artifact_id,
                "artifact": artifact.content,
            },
            iteration,
        )

        return artifact


# ---------------------------------------------------------------------------
# Agent 3 — Pitch Architect
# ---------------------------------------------------------------------------

class PitchArchitect(Agent):
    name = "pitch_architect"

    def run(
        self,
        domain: str,
        research: Artifact,
        strategy: Artifact,
        iteration: int = 0,
    ) -> Artifact:

        self.log(
            "agent_started",
            {
                "research_artifact_id": research.artifact_id,
                "strategy_artifact_id": strategy.artifact_id,
            },
            iteration,
        )

        s = strategy.content
        r = research.content

        slides = [
            {
                "slide": 1,
                "title": "Company / Vision",
                "purpose": "State the company and ambitious outcome.",
                "content": s["startup_concept"],
                "evidence_needed": ["One-sentence company description"],
            },
            {
                "slide": 2,
                "title": "Problem",
                "purpose": "Make the pain concrete and urgent.",
                "content": r["core_problem"],
                "evidence_needed": [
                    "Customer interviews",
                    "Cost of the existing problem",
                    "Quantified workflow inefficiency",
                ],
            },
            {
                "slide": 3,
                "title": "Customer",
                "purpose": "Define the initial wedge.",
                "content": s["ideal_customer_profile"],
                "evidence_needed": [
                    "Customer persona",
                    "Buyer",
                    "Early adopter characteristics",
                ],
            },
            {
                "slide": 4,
                "title": "Solution / Product",
                "purpose": "Show how the product solves the problem.",
                "content": s["value_proposition"],
                "evidence_needed": [
                    "Product screenshot",
                    "Workflow diagram",
                    "Before/after example",
                ],
            },
            {
                "slide": 5,
                "title": "Why Now",
                "purpose": "Explain the timing.",
                "content": r["market_drivers"],
                "evidence_needed": [
                    "Market trend data",
                    "Technology adoption data",
                ],
            },
            {
                "slide": 6,
                "title": "Market Opportunity",
                "purpose": "Establish venture-scale potential.",
                "content": (
                    "TAM → SAM → initial beachhead market for "
                    f"{domain}."
                ),
                "evidence_needed": [
                    "Bottom-up market sizing",
                    "Industry revenue data",
                    "Number of target customers",
                ],
            },
            {
                "slide": 7,
                "title": "Business Model",
                "purpose": "Explain how the company makes money.",
                "content": s["business_model"],
                "evidence_needed": [
                    "Pricing hypothesis",
                    "Gross margin",
                    "Expansion assumptions",
                ],
            },
            {
                "slide": 8,
                "title": "Go-To-Market",
                "purpose": "Show a credible path to initial customers.",
                "content": s["go_to_market"],
                "evidence_needed": [
                    "Pipeline",
                    "Pilot strategy",
                    "Customer acquisition motion",
                ],
            },
            {
                "slide": 9,
                "title": "Competition / Moat",
                "purpose": "Explain why this company wins.",
                "content": {
                    "alternatives": r["competitive_categories"],
                    "moat": s["competitive_moat"],
                },
                "evidence_needed": [
                    "Competitive matrix",
                    "Product differentiation",
                    "Defensibility evidence",
                ],
            },
            {
                "slide": 10,
                "title": "Traction / Validation",
                "purpose": "Prove customer demand.",
                "content": (
                    "Demonstrate pilots, revenue, retention, usage, "
                    "customer testimonials, or validated experiments."
                ),
                "evidence_needed": [
                    "Revenue",
                    "Users",
                    "Growth",
                    "Retention",
                    "Pilot results",
                ],
            },
            {
                "slide": 11,
                "title": "Team",
                "purpose": "Explain founder-market fit.",
                "content": (
                    "Founders, relevant domain expertise, technical "
                    "capabilities, and unique insight."
                ),
                "evidence_needed": [
                    "Founder bios",
                    "Relevant achievements",
                ],
            },
            {
                "slide": 12,
                "title": "Fundraise / Roadmap",
                "purpose": "State what the company needs and what it will achieve.",
                "content": (
                    "Funding request linked to measurable milestones "
                    "over the next 12–24 months."
                ),
                "evidence_needed": [
                    "Amount sought",
                    "Use of funds",
                    "Milestones",
                    "Runway",
                ],
            },
        ]

        artifact = Artifact.create(
            name="pitch_deck",
            producer=self.name,
            content={
                "deck_title": f"{domain.title()} — Investor Pitch",
                "narrative": [
                    "A painful problem exists",
                    "The customer is identifiable",
                    "A new solution is possible now",
                    "The market is large",
                    "The business can scale",
                    "The team can execute",
                    "Evidence reduces investor risk",
                ],
                "slides": slides,
            },
        )

        self.log(
            "artifact_created",
            {
                "artifact_id": artifact.artifact_id,
                "slide_count": len(slides),
            },
            iteration,
        )

        return artifact


# ---------------------------------------------------------------------------
# Agent 4 — Investment Critic
# ---------------------------------------------------------------------------

class InvestmentCritic(Agent):
    name = "investment_critic"

    def run(
        self,
        deck: Artifact,
        research: Artifact,
        strategy: Artifact,
        iteration: int = 0,
    ) -> Artifact:

        self.log(
            "agent_started",
            {
                "deck_artifact_id": deck.artifact_id,
                "research_artifact_id": research.artifact_id,
                "strategy_artifact_id": strategy.artifact_id,
            },
            iteration,
        )

        slides = deck.content["slides"]

        # Simple deterministic scoring for the demo.
        evidence_count = sum(
            len(slide.get("evidence_needed", []))
            for slide in slides
        )

        scores = {
            "problem": 8,
            "customer": 7,
            "solution": 8,
            "market": 6,
            "business_model": 7,
            "go_to_market": 6,
            "competition": 6,
            "traction": 4,
            "team": 5,
            "fundraise": 7,
        }

        average = round(sum(scores.values()) / len(scores), 1)

        required_changes = [
            "Replace generic market claims with bottom-up market sizing.",
            "Add concrete customer interviews or pilot evidence.",
            "Quantify the economic value of the problem.",
            "Strengthen competitive differentiation with a comparison matrix.",
            "Explain founder-market fit and why this team has an unfair advantage.",
        ]

        if iteration > 0:
            required_changes = [
                "Add quantified proof wherever possible.",
                "Remove generic AI/automation claims.",
                "Connect every major market assertion to evidence.",
            ]

        artifact = Artifact.create(
            name="investment_critique",
            producer=self.name,
            content={
                "overall_score": average,
                "scores": scores,
                "strengths": [
                    "Clear problem-to-solution narrative",
                    "Logical SaaS business model",
                    "Coherent go-to-market hypothesis",
                    "Deck has a complete investor narrative",
                ],
                "weaknesses": required_changes,
                "required_changes": required_changes,
                "evidence_items_requested": evidence_count,
                "recommendation": (
                    "REVISE" if average < 8 else "READY"
                ),
            },
        )

        self.log(
            "critique_created",
            artifact.content,
            iteration,
        )

        return artifact


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

class AcceleratorWorkflow:
    """
    Coordinates all agents.

    Important:
      - Agents do not directly call one another.
      - The orchestrator owns sequencing.
      - Artifacts are the communication protocol.
      - Critic feedback can send the workflow back to strategy.
    """

    def __init__(self, max_iterations: int = 2):
        self.workflow_id = str(uuid.uuid4())
        self.logger = WorkflowLogger()
        self.max_iterations = max_iterations

        self.researcher = MarketResearcher(
            self.logger,
            self.workflow_id,
        )

        self.strategist = StrategyAgent(
            self.logger,
            self.workflow_id,
        )

        self.architect = PitchArchitect(
            self.logger,
            self.workflow_id,
        )

        self.critic = InvestmentCritic(
            self.logger,
            self.workflow_id,
        )

    def run(self, domain: str) -> dict[str, Any]:

        self.logger.log(
            self.workflow_id,
            "orchestrator",
            "workflow_started",
            {"domain": domain},
        )

        print("\n" + "=" * 70)
        print("MULTI-AGENT STARTUP ACCELERATOR")
        print("=" * 70)
        print(f"Domain: {domain}")
        print(f"Workflow ID: {self.workflow_id}\n")

        # Stage 1: Research
        print("[1/4] Market Researcher...")
        research = self.researcher.run(domain)

        # Stage 2: Initial strategy
        print("[2/4] Strategy Agent...")
        strategy = self.strategist.run(domain, research)

        critique = None
        deck = None

        for iteration in range(self.max_iterations):

            print(
                f"[3/4] Pitch Architect "
                f"(iteration {iteration + 1})..."
            )

            deck = self.architect.run(
                domain,
                research,
                strategy,
                iteration,
            )

            print(
                f"[4/4] Investment Critic "
                f"(iteration {iteration + 1})..."
            )

            critique = self.critic.run(
                deck,
                research,
                strategy,
                iteration,
            )

            score = critique.content["overall_score"]
            recommendation = critique.content["recommendation"]

            print(
                f"      Investor score: {score}/10 "
                f"→ {recommendation}"
            )

            if recommendation == "READY":
                break

            # Feedback loop:
            # critic -> strategy -> architect -> critic
            if iteration < self.max_iterations - 1:
                print("      Sending critic feedback back to Strategy...\n")

                strategy = self.strategist.run(
                    domain,
                    research,
                    iteration=iteration + 1,
                    previous_critique=critique,
                )

        self.logger.log(
            self.workflow_id,
            "orchestrator",
            "workflow_completed",
            {
                "research_artifact_id": research.artifact_id,
                "strategy_artifact_id": strategy.artifact_id,
                "deck_artifact_id": deck.artifact_id,
                "critique_artifact_id": critique.artifact_id,
                "final_score": critique.content["overall_score"],
            },
        )

        return {
            "workflow_id": self.workflow_id,
            "domain": domain,
            "research": research,
            "strategy": strategy,
            "deck": deck,
            "critique": critique,
        }


# ---------------------------------------------------------------------------
# Presentation
# ---------------------------------------------------------------------------

def print_result(result: dict[str, Any]) -> None:
    deck = result["deck"].content
    critique = result["critique"].content

    print("\n" + "=" * 70)
    print("FINAL PITCH DECK OUTLINE")
    print("=" * 70)

    print(f"\n{deck['deck_title']}\n")

    for slide in deck["slides"]:
        print(
            f"{slide['slide']:02d}. {slide['title']}"
        )
        print(
            f"    Purpose: {slide['purpose']}"
        )
        print(
            f"    Content: {slide['content']}"
        )

        if slide["evidence_needed"]:
            print("    Evidence:")
            for evidence in slide["evidence_needed"]:
                print(f"      - {evidence}")

        print()

    print("=" * 70)
    print("INVESTMENT CRITIQUE")
    print("=" * 70)
    print(f"Score: {critique['overall_score']}/10")
    print(f"Recommendation: {critique['recommendation']}")

    print("\nRequired improvements:")
    for item in critique["required_changes"]:
        print(f"  - {item}")

    print(
        "\nTrace log: logs/workflow.jsonl"
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    if len(sys.argv) < 2:
        domain = input(
            "Enter a startup domain: "
        ).strip()

        if not domain:
            domain = "AI-powered inventory management"

    else:
        domain = " ".join(sys.argv[1:])

    workflow = AcceleratorWorkflow(
        max_iterations=2
    )

    result = workflow.run(domain)

    print_result(result)


if __name__ == "__main__":
    main()