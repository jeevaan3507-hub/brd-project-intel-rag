# Stakeholder Kickoff Notes — Enterprise Onboarding Portal Redesign

Date: 2026-10-12
Participants: Maya Lin (VP Operations), Carlos Mendez (Product Lead), Priya Rao (Compliance Lead), Sam Brooks (Engineering Manager)

## Business Objectives
- We must cut average enterprise customer onboarding time from 21 days down to 10 days by Q2 2027.
- Target self-service completion rate should reach at least 75% of new mid-market accounts without manual ops intervention.
- Reduce onboarding support tickets by 40% within 90 days of launch.

## Functional Requirements
- Customers must be able to upload KYC verification documents directly through a guided checklist wizard.
- The system shall automatically send email and Slack reminders when a required document is pending for more than 48 hours.
- Ops analysts need a unified status dashboard showing each account's stage, owner, blocker reason, and SLA countdown.
- Role-based access control must separate Customer Admin, Ops Analyst, and Compliance Reviewer permissions.

## Non-Functional Requirements
- All uploaded KYC documents must be encrypted at rest using AES-256 and in transit via TLS 1.3.
- The portal must maintain 99.9% uptime during business hours across US and EMEA time zones.
- Audit logs must retain every document approval, rejection, and override action for 7 years.

## Risks & Dependencies
- Risk: Third-party KYC verification vendor API may experience rate limits during end-of-quarter onboarding spikes.
- Risk: Legacy CRM data mapping errors could delay migration of active mid-market cohorts.
- Dependency: Identity team must deliver SSO SAML 2.0 integration before UAT starts on March 1, 2027.
- Assumption: Customers provide accurate corporate tax IDs prior to submitting the checklist.
- Issue: Current staging environment lacks anonymized production-like KYC test files.

## Timeline & Stakeholder Alignment
- Target MVP launch is April 15, 2027.
- Carlos Mendez requested launching without mandatory manual compliance sign-off for accounts under $10k ACV to speed onboarding.
- Priya Rao insisted that every single account regardless of ACV must require manual compliance sign-off before activation.
- Sam Brooks noted that mobile app redesign is explicitly out of scope for Phase 1.
