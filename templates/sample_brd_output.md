# Business Requirements Document — Enterprise Onboarding Portal Redesign

## 1. Business Objectives
- **OBJ-01:** We must cut average enterprise customer onboarding time from 21 days down to 10 days by Q2 2027. `[fintech_onboarding_notes.md#C03]`
- **OBJ-02:** Target self-service completion rate should reach at least 75% of new mid-market accounts without manual ops intervention. `[fintech_onboarding_notes.md#C04]`
- **OBJ-03:** Reduce onboarding support tickets by 40% within 90 days of launch. `[fintech_onboarding_notes.md#C05]`

## 2. Functional Requirements
- **FR-01 (High):** Every automated onboarding approval must be backed by a documented risk rule and weekly sample audit. `[compliance_policy.md#C04]`
- **FR-02 (High):** External vendor outages longer than 30 minutes must trigger an automatic fallback manual review queue. `[compliance_policy.md#C05]`
- **FR-03 (Low):** Standard enterprise SLA for KYC document review is 24 business hours. `[compliance_policy.md#C06]`
- **FR-04 (High):** Escalations beyond 48 hours must notify the VP Operations and assigned Compliance Reviewer. `[compliance_policy.md#C07]`
- **FR-05 (Low):** Weekly steering committee reviews require an updated RAID log and milestone burn-up chart every Friday. `[compliance_policy.md#C08]`
- **FR-06 (High):** Customers must be able to upload KYC verification documents directly through a guided checklist wizard. `[fintech_onboarding_notes.md#C06]`
- **FR-07 (High):** The system shall automatically send email and Slack reminders when a required document is pending for more than 48 hours. `[fintech_onboarding_notes.md#C07]`
- **FR-08 (Medium):** Ops analysts need a unified status dashboard showing each account's stage, owner, blocker reason, and SLA countdown. `[fintech_onboarding_notes.md#C08]`
- **FR-09 (High):** Role-based access control must separate Customer Admin, Ops Analyst, and Compliance Reviewer permissions. `[fintech_onboarding_notes.md#C09]`

## 3. Non-Functional Requirements
- **NFR-01 (High):** Sensitive customer records including KYC passports and tax IDs must be stored exclusively in encrypted regional vaults. `[compliance_policy.md#C03]`
- **NFR-02 (High):** All uploaded KYC documents must be encrypted at rest using AES-256 and in transit via TLS 1.3. `[fintech_onboarding_notes.md#C10]`
- **NFR-03 (High):** The portal must maintain 99.9% uptime during business hours across US and EMEA time zones. `[fintech_onboarding_notes.md#C11]`
- **NFR-04 (High):** Audit logs must retain every document approval, rejection, and override action for 7 years. `[fintech_onboarding_notes.md#C12]`

## 4. Out of Scope
- Sam Brooks noted that mobile app redesign is explicitly out of scope for Phase 1. `[fintech_onboarding_notes.md#C21]`

## 5. User Stories & Gherkin Acceptance Criteria
### US-01 (High) `[compliance_policy.md#C04]`
As a Compliance Reviewer, I want onboarding approval must be backed by a documented risk rule and weekly sample audit, so that operational efficiency and compliance targets are met.
  - Given an authenticated Compliance Reviewer, when they perform the workflow step, then the system satisfies: "Every automated onboarding approval must be backed by a documented risk rule and weekly sample audit.".
  - Given invalid or incomplete input, when submitted, then a clear validation message is logged and shown.
### US-02 (High) `[compliance_policy.md#C05]`
As a Enterprise Customer, I want external vendor outages longer than 30 minutes must trigger an automatic fallback manual review queue, so that operational efficiency and compliance targets are met.
  - Given an authenticated Enterprise Customer, when they perform the workflow step, then the system satisfies: "External vendor outages longer than 30 minutes must trigger an automatic fallback manual review queue.".
  - Given invalid or incomplete input, when submitted, then a clear validation message is logged and shown.
### US-03 (Low) `[compliance_policy.md#C06]`
As a Enterprise Customer, I want standard enterprise SLA for KYC document review is 24 business hours, so that operational efficiency and compliance targets are met.
  - Given an authenticated Enterprise Customer, when they perform the workflow step, then the system satisfies: "Standard enterprise SLA for KYC document review is 24 business hours.".
  - Given invalid or incomplete input, when submitted, then a clear validation message is logged and shown.
### US-04 (High) `[compliance_policy.md#C07]`
As a Compliance Reviewer, I want escalations beyond 48 hours must notify the VP Operations and assigned Compliance Reviewer, so that operational efficiency and compliance targets are met.
  - Given an authenticated Compliance Reviewer, when they perform the workflow step, then the system satisfies: "Escalations beyond 48 hours must notify the VP Operations and assigned Compliance Reviewer.".
  - Given invalid or incomplete input, when submitted, then a clear validation message is logged and shown.
### US-05 (Low) `[compliance_policy.md#C08]`
As a Enterprise Customer, I want weekly steering committee reviews require an updated RAID log and milestone burn-up chart every Friday, so that operational efficiency and compliance targets are met.
  - Given an authenticated Enterprise Customer, when they perform the workflow step, then the system satisfies: "Weekly steering committee reviews require an updated RAID log and milestone burn-up chart every Friday.".
  - Given invalid or incomplete input, when submitted, then a clear validation message is logged and shown.
### US-06 (High) `[fintech_onboarding_notes.md#C06]`
As a Enterprise Customer, I want must be able to upload KYC verification documents directly through a guided checklist wizard, so that operational efficiency and compliance targets are met.
  - Given an authenticated Enterprise Customer, when they perform the workflow step, then the system satisfies: "Customers must be able to upload KYC verification documents directly through a guided checklist wizard.".
  - Given invalid or incomplete input, when submitted, then a clear validation message is logged and shown.
### US-07 (High) `[fintech_onboarding_notes.md#C07]`
As a Enterprise Customer, I want shall automatically send email and Slack reminders when a required document is pending for more than 48 hours, so that operational efficiency and compliance targets are met.
  - Given an authenticated Enterprise Customer, when they perform the workflow step, then the system satisfies: "The system shall automatically send email and Slack reminders when a required document is pending for more than 48 hours.".
  - Given invalid or incomplete input, when submitted, then a clear validation message is logged and shown.
### US-08 (Medium) `[fintech_onboarding_notes.md#C08]`
As a Ops Analyst, I want need a unified status dashboard showing each account's stage, owner, blocker reason, and SLA countdown, so that operational efficiency and compliance targets are met.
  - Given an authenticated Ops Analyst, when they perform the workflow step, then the system satisfies: "Ops analysts need a unified status dashboard showing each account's stage, owner, blocker reason, and SLA countdown.".
  - Given invalid or incomplete input, when submitted, then a clear validation message is logged and shown.
### US-09 (High) `[fintech_onboarding_notes.md#C09]`
As a Compliance Reviewer, I want role-based access control must separate Customer Admin, Ops Analyst, and Compliance Reviewer permissions, so that operational efficiency and compliance targets are met.
  - Given an authenticated Compliance Reviewer, when they perform the workflow step, then the system satisfies: "Role-based access control must separate Customer Admin, Ops Analyst, and Compliance Reviewer permissions.".
  - Given invalid or incomplete input, when submitted, then a clear validation message is logged and shown.

## 6. RAID Log
| ID | Type | Severity | Description | Citation |
| --- | --- | --- | --- | --- |
| RAID-01 | Risk | High | Third-party KYC verification vendor API may experience rate limits during end-of-quarter onboarding spikes. | `fintech_onboarding_notes.md#C13` |
| RAID-02 | Risk | High | Legacy CRM data mapping errors could delay migration of active mid-market cohorts. | `fintech_onboarding_notes.md#C14` |
| RAID-03 | Dependency | High | Identity team must deliver SSO SAML 2.0 integration before UAT starts on March 1, 2027. | `fintech_onboarding_notes.md#C15` |
| RAID-04 | Assumption | Medium | Customers provide accurate corporate tax IDs prior to submitting the checklist. | `fintech_onboarding_notes.md#C16` |
| RAID-05 | Issue | Medium | Current staging environment lacks anonymized production-like KYC test files. | `fintech_onboarding_notes.md#C17` |

## 7. Detected Stakeholder Conflicts
- **CF-01 (Compliance Sign-Off Policy):** Carlos Mendez requested launching without mandatory manual compliance sign-off for accounts under $10k ACV to speed onboarding. [fintech_onboarding_notes.md#C19] **vs.** Priya Rao insisted that every single account regardless of ACV must require manual compliance sign-off before activation. [fintech_onboarding_notes.md#C20] → *Resolution:* Escalate to Steering Committee to define a risk-tiered approval matrix (e.g., automated checks for low-risk accounts + weekly sample audit per policy).

## 8. RACI Matrix
| Deliverable | Sponsor | Product Lead | BA / PM | Compliance | Engineering |
| --- | --- | --- | --- | --- | --- |
| Business Requirements Document (BRD) | A | C | R | C | I |
| Compliance & Security Controls | I | C | I | A/R | C |
| Technical Architecture & SAML SSO | I | I | C | C | A/R |
| UAT Sign-Off & Go-Live Readiness | A | R | R | C | C |
