"""Automated BRD, User Story, RAID Log, RACI, and Stakeholder Conflict extractor."""

from __future__ import annotations

import csv
import io
import re
from dataclasses import asdict, dataclass

from src.hybrid_rag import Chunk, chunk_markdown


@dataclass(frozen=True)
class RequirementItem:
    req_id: str
    category: str  # "Objective" | "FR" | "NFR" | "Out-of-Scope"
    statement: str
    priority: str
    citation: str


@dataclass(frozen=True)
class UserStory:
    story_id: str
    persona: str
    story: str
    acceptance_criteria: list[str]
    priority: str
    citation: str


@dataclass(frozen=True)
class RaidItem:
    raid_id: str
    item_type: str  # "Risk" | "Assumption" | "Issue" | "Dependency"
    description: str
    severity: str
    citation: str


@dataclass(frozen=True)
class ConflictItem:
    conflict_id: str
    topic: str
    position_a: str
    position_b: str
    recommendation: str


@dataclass(frozen=True)
class BrdPackage:
    project_title: str
    objectives: list[RequirementItem]
    functional_requirements: list[RequirementItem]
    non_functional_requirements: list[RequirementItem]
    out_of_scope: list[RequirementItem]
    user_stories: list[UserStory]
    raid_log: list[RaidItem]
    conflicts: list[ConflictItem]
    raci: list[dict[str, str]]

    def to_dict(self) -> dict:
        return asdict(self)

    def to_markdown(self) -> str:
        lines = [f"# Business Requirements Document — {self.project_title}", ""]
        lines.append("## 1. Business Objectives")
        for r in self.objectives:
            lines.append(f"- **{r.req_id}:** {r.statement} `[{r.citation}]`")
        lines.append("\n## 2. Functional Requirements")
        for r in self.functional_requirements:
            lines.append(f"- **{r.req_id} ({r.priority}):** {r.statement} `[{r.citation}]`")
        lines.append("\n## 3. Non-Functional Requirements")
        for r in self.non_functional_requirements:
            lines.append(f"- **{r.req_id} ({r.priority}):** {r.statement} `[{r.citation}]`")
        lines.append("\n## 4. Out of Scope")
        for r in self.out_of_scope:
            lines.append(f"- {r.statement} `[{r.citation}]`")
        lines.append("\n## 5. User Stories & Gherkin Acceptance Criteria")
        for s in self.user_stories:
            lines.append(f"### {s.story_id} ({s.priority}) `[{s.citation}]`")
            lines.append(s.story)
            for ac in s.acceptance_criteria:
                lines.append(f"  - {ac}")
        lines.append("\n## 6. RAID Log")
        lines.append("| ID | Type | Severity | Description | Citation |")
        lines.append("| --- | --- | --- | --- | --- |")
        for item in self.raid_log:
            lines.append(f"| {item.raid_id} | {item.item_type} | {item.severity} | {item.description} | `{item.citation}` |")
        lines.append("\n## 7. Detected Stakeholder Conflicts")
        if not self.conflicts:
            lines.append("- None detected.")
        for c in self.conflicts:
            lines.append(f"- **{c.conflict_id} ({c.topic}):** {c.position_a} **vs.** {c.position_b} → *Resolution:* {c.recommendation}")
        lines.append("\n## 8. RACI Matrix")
        lines.append("| Deliverable | Sponsor | Product Lead | BA / PM | Compliance | Engineering |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for row in self.raci:
            lines.append(
                f"| {row['deliverable']} | {row['sponsor']} | {row['product']} | "
                f"{row['ba_pm']} | {row['compliance']} | {row['engineering']} |"
            )
        return "\n".join(lines)

    def backlog_csv(self) -> str:
        """Export User Stories as a Jira-ready CSV backlog."""
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["Issue Type", "Key", "Summary", "Description", "Priority", "Labels"])
        for s in self.user_stories:
            summary = f"{s.persona}: {s.story[:80]}"
            desc = s.story + "\n\nAcceptance Criteria:\n" + "\n".join(f"- {ac}" for ac in s.acceptance_criteria)
            writer.writerow(["Story", s.story_id, summary, desc, s.priority, "brd-generated"])
        return buf.getvalue()


def _infer_persona(text: str) -> str:
    low = text.lower()
    if "compliance" in low or "audit" in low:
        return "Compliance Reviewer"
    if "ops" in low or "analyst" in low or "dashboard" in low:
        return "Ops Analyst"
    if "admin" in low or "role-based" in low:
        return "Customer Admin"
    return "Enterprise Customer"


def _infer_priority(text: str) -> str:
    low = text.lower()
    if any(k in low for k in ("must", "shall", "required", "encrypt", "99.9%", "audit")):
        return "High"
    if any(k in low for k in ("need", "should", "target")):
        return "Medium"
    return "Low"


def _detect_conflicts(chunks: list[Chunk]) -> list[ConflictItem]:
    """Heuristic conflict detector comparing opposing stakeholder positions on the same topic."""
    conflicts: list[ConflictItem] = []
    cid = 1
    compliance_pos = [c for c in chunks if "manual compliance sign-off" in c.text.lower() or "manual review" in c.text.lower()]
    for i, a in enumerate(compliance_pos):
        for b in compliance_pos[i + 1 :]:
            a_skip = "without" in a.text.lower()
            b_force = "every single" in b.text.lower() or "regardless" in b.text.lower()
            b_skip = "without" in b.text.lower()
            a_force = "every single" in a.text.lower() or "regardless" in a.text.lower()
            if (a_skip and b_force) or (b_skip and a_force):
                conflicts.append(
                    ConflictItem(
                        conflict_id=f"CF-{cid:02d}",
                        topic="Compliance Sign-Off Policy",
                        position_a=f"{a.text} [{a.chunk_id}]",
                        position_b=f"{b.text} [{b.chunk_id}]",
                        recommendation="Escalate to Steering Committee to define a risk-tiered approval matrix (e.g., automated checks for low-risk accounts + weekly sample audit per policy).",
                    )
                )
                cid += 1
    return conflicts


def generate_brd_package(documents: dict[str, str], project_title: str = "Enterprise Initiative") -> BrdPackage:
    """Parse stakeholder markdown notes/policies into a structured, cited BRD package."""
    all_chunks: list[Chunk] = []
    for name, text in documents.items():
        all_chunks.extend(chunk_markdown(name, text))

    objectives: list[RequirementItem] = []
    frs: list[RequirementItem] = []
    nfrs: list[RequirementItem] = []
    out_of_scope: list[RequirementItem] = []
    raid: list[RaidItem] = []
    stories: list[UserStory] = []

    for c in all_chunks:
        sec = c.section.lower()
        low = c.text.lower()

        if "out of scope" in low:
            out_of_scope.append(RequirementItem(f"OOS-{len(out_of_scope)+1:02d}", "Out-of-Scope", c.text, "Deferred", c.chunk_id))
            continue

        if any(k in sec for k in ("objective", "goal")):
            objectives.append(RequirementItem(f"OBJ-{len(objectives)+1:02d}", "Objective", c.text, "High", c.chunk_id))
        elif "non-functional" in sec or any(k in low for k in ("encrypt", "uptime", "audit logs", "retain")):
            nfrs.append(RequirementItem(f"NFR-{len(nfrs)+1:02d}", "NFR", c.text, _infer_priority(c.text), c.chunk_id))
        elif "functional" in sec or "sla" in sec or "compliance control" in sec:
            prio = _infer_priority(c.text)
            req_id = f"FR-{len(frs)+1:02d}"
            frs.append(RequirementItem(req_id, "FR", c.text, prio, c.chunk_id))

            persona = _infer_persona(c.text)
            clean_action = re.sub(r"^(customers|the system|ops analysts|sensitive customer records|every automated)\s+", "", c.text, flags=re.IGNORECASE).rstrip(".")
            stories.append(
                UserStory(
                    story_id=f"US-{len(stories)+1:02d}",
                    persona=persona,
                    story=f"As a {persona}, I want {clean_action[0].lower() + clean_action[1:] if clean_action else c.text}, so that operational efficiency and compliance targets are met.",
                    acceptance_criteria=[
                        f"Given an authenticated {persona}, when they perform the workflow step, then the system satisfies: \"{c.text}\".",
                        "Given invalid or incomplete input, when submitted, then a clear validation message is logged and shown.",
                    ],
                    priority=prio,
                    citation=c.chunk_id,
                )
            )
        elif re.match(r"^(risk|assumption|issue|dependency)\s*:", low):
            item_type = c.text.split(":", 1)[0].strip().capitalize()
            desc = c.text.split(":", 1)[1].strip()
            severity = "High" if item_type in ("Risk", "Dependency") else "Medium"
            raid.append(RaidItem(f"RAID-{len(raid)+1:02d}", item_type, desc, severity, c.chunk_id))

    conflicts = _detect_conflicts(all_chunks)
    raci = [
        {"deliverable": "Business Requirements Document (BRD)", "sponsor": "A", "product": "C", "ba_pm": "R", "compliance": "C", "engineering": "I"},
        {"deliverable": "Compliance & Security Controls", "sponsor": "I", "product": "C", "ba_pm": "I", "compliance": "A/R", "engineering": "C"},
        {"deliverable": "Technical Architecture & SAML SSO", "sponsor": "I", "product": "I", "ba_pm": "C", "compliance": "C", "engineering": "A/R"},
        {"deliverable": "UAT Sign-Off & Go-Live Readiness", "sponsor": "A", "product": "R", "ba_pm": "R", "compliance": "C", "engineering": "C"},
    ]

    return BrdPackage(
        project_title=project_title,
        objectives=objectives,
        functional_requirements=frs,
        non_functional_requirements=nfrs,
        out_of_scope=out_of_scope,
        user_stories=stories,
        raid_log=raid,
        conflicts=conflicts,
        raci=raci,
    )
