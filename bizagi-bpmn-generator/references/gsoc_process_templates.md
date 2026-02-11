# GSOC Process Templates for Crisis24 PSG

## Overview

This reference contains pre-defined process templates for common Crisis24 PSG Global Security Operations Center (GSOC) workflows. Each template provides the process structure that can be passed to the BPMN generator script or used as a blueprint for manual XML creation.

---

## Template 1: Incident Response Process

**Description**: Standard incident triage, assessment, and resolution workflow.

**Lanes**: GSOC Analyst, Duty Manager, Intel Team, Client Services

**Process Flow**:
1. START: Alert Received (Message Start Event)
2. TASK (User): Log Incident in Salesforce [GSOC Analyst]
3. TASK (User): Triage and Classify Incident [GSOC Analyst]
4. GATEWAY (Exclusive): Severity Level?
   - Critical/High → TASK (User): Escalate to Duty Manager [Duty Manager]
   - Medium → TASK (User): Assign to Intel Team [Intel Team]
   - Low → TASK (Script): Auto-Log and Monitor [GSOC Analyst]
5. PARALLEL GATEWAY: Initiate Response (after escalation)
   - Path A: TASK (User): Conduct Threat Assessment [Intel Team]
   - Path B: TASK (User): Notify Client [Client Services]
6. PARALLEL GATEWAY: Merge
7. TASK (User): Develop Response Plan [Duty Manager]
8. GATEWAY (Exclusive): Approved?
   - Yes → TASK (User): Execute Response Plan [GSOC Analyst]
   - No → Loop back to Develop Response Plan
9. TASK (User): Document Resolution [GSOC Analyst]
10. TASK (Script): Close Case in Salesforce [GSOC Analyst]
11. END: Incident Resolved

**Recommended Extended Attributes**:
- Tasks: SOP Reference, Estimated Duration, Salesforce Case ID, Priority Level
- Gateways: Decision Criteria, Escalation Matrix Reference
- Process: Process Owner, SLA Target, Compliance Requirements

---

## Template 2: Travel Security Request

**Description**: End-to-end travel security assessment and support for UHNW clients.

**Lanes**: Client Services, GSOC Analyst, Intel Team, EP Team Lead

**Process Flow**:
1. START: Travel Request Received (Message Start Event)
2. TASK (User): Review Travel Request Details [Client Services]
3. TASK (User): Create Travel Security Case [Client Services]
4. PARALLEL GATEWAY: Initiate Assessment
   - Path A: TASK (User): Conduct Destination Risk Assessment [Intel Team]
   - Path B: TASK (User): Review Client Profile and Requirements [Client Services]
5. PARALLEL GATEWAY: Merge Assessment
6. GATEWAY (Exclusive): Risk Level?
   - High → SUB-PROCESS: Enhanced Security Planning
     - TASK: Assign EP Detail [EP Team Lead]
     - TASK: Coordinate Advance Work [EP Team Lead]
     - TASK: Prepare Security Brief [Intel Team]
   - Standard → TASK (User): Prepare Travel Advisory [Intel Team]
7. TASK (User): Compile Travel Security Package [GSOC Analyst]
8. TASK (Send): Send Package to Client [Client Services]
9. GATEWAY (Exclusive): Client Approved?
   - Yes → TASK (User): Activate Monitoring Protocol [GSOC Analyst]
   - No → TASK (User): Revise Package [GSOC Analyst] → Loop back
10. TIMER INTERMEDIATE: Monitor Through Travel Duration
11. TASK (User): Conduct Post-Travel Debrief [Client Services]
12. TASK (Script): Close Case [GSOC Analyst]
13. END: Travel Complete

---

## Template 3: Executive Protection Deployment

**Description**: Planning and execution of executive protection details.

**Lanes**: EP Team Lead, EP Agents, GSOC Analyst, Intel Team, Client Services

**Process Flow**:
1. START: EP Request Received
2. TASK (User): Assess Protection Requirements [EP Team Lead]
3. GATEWAY (Exclusive): Detail Type?
   - Full Detail → TASK: Assign Full EP Team [EP Team Lead]
   - Light Detail → TASK: Assign Reduced Team [EP Team Lead]
   - Surveillance Only → TASK: Assign Surveillance Unit [EP Team Lead]
4. PARALLEL GATEWAY: Pre-Deployment
   - Path A: TASK (User): Conduct Advance Survey [EP Agents]
   - Path B: TASK (User): Prepare Intel Brief [Intel Team]
   - Path C: TASK (User): Coordinate Logistics [EP Team Lead]
5. PARALLEL GATEWAY: Merge Pre-Deployment
6. TASK (User): Conduct Team Briefing [EP Team Lead]
7. TASK (User): Deploy Protection Detail [EP Agents]
8. BOUNDARY EVENT (Timer): SLA Check — attached to Deploy task
   - If breached → TASK (Script): Escalation Alert [GSOC Analyst]
9. TASK (User): Monitor Active Detail [GSOC Analyst]
10. GATEWAY (Event-Based): Awaiting Completion
    - Timer → Check-in overdue → TASK: Initiate Emergency Protocol
    - Message → Detail Complete → Continue
11. TASK (User): Conduct Post-Op Debrief [EP Team Lead]
12. TASK (User): Submit After-Action Report [EP Agents]
13. TASK (Script): Update Client Record [Client Services]
14. END: Deployment Complete

---

## Template 4: Threat Intelligence Report

**Description**: Process for producing and distributing threat intelligence reports.

**Lanes**: Intel Analyst, Senior Intel Analyst, GSOC Manager, Client Services

**Process Flow**:
1. START: Intelligence Requirement Identified
2. TASK (User): Define Collection Requirements [Senior Intel Analyst]
3. TASK (User): Collect Open Source Intelligence [Intel Analyst]
4. TASK (User): Analyze and Correlate Data [Intel Analyst]
5. TASK (User): Draft Intelligence Report [Intel Analyst]
6. TASK (User): Peer Review Report [Senior Intel Analyst]
7. GATEWAY (Exclusive): Approved?
   - Yes → Continue
   - Revisions Needed → Loop to Draft
   - Rejected → END: Report Cancelled
8. TASK (User): Approve for Distribution [GSOC Manager]
9. GATEWAY (Exclusive): Distribution Level?
   - Client-Specific → TASK (Send): Send to Specific Client [Client Services]
   - All Clients → TASK (Send): Broadcast to Client Base [Client Services]
   - Internal Only → TASK (Script): File Internally [Intel Analyst]
10. TASK (Script): Archive Report [Intel Analyst]
11. END: Report Published

---

## Template 5: GSOC Shift Handover

**Description**: Standard operating procedure for shift transitions in the GSOC.

**Lanes**: Outgoing Shift Lead, Incoming Shift Lead, GSOC Manager

**Process Flow**:
1. START: Shift End Timer (Timer Start Event - scheduled)
2. TASK (User): Compile Shift Summary [Outgoing Shift Lead]
3. TASK (User): Review Active Cases [Outgoing Shift Lead]
4. TASK (User): Update Case Status in Salesforce [Outgoing Shift Lead]
5. TASK (User): Prepare Handover Brief [Outgoing Shift Lead]
6. TASK (User): Conduct Verbal Handover [Outgoing Shift Lead]
7. TASK (User): Acknowledge Handover [Incoming Shift Lead]
8. GATEWAY (Exclusive): Outstanding Critical Items?
   - Yes → TASK (User): Brief GSOC Manager [Incoming Shift Lead]
   - No → Continue
9. TASK (User): Verify System Access and Comms [Incoming Shift Lead]
10. TASK (Script): Log Handover Complete [Incoming Shift Lead]
11. END: Handover Complete

---

## Template 6: Vendor/Subcontractor Activation

**Description**: Process for activating third-party security vendors for client support.

**Lanes**: GSOC Analyst, Operations Manager, Vendor Management, Finance

**Process Flow**:
1. START: Vendor Support Required
2. TASK (User): Identify Vendor Requirements [GSOC Analyst]
3. TASK (User): Select Qualified Vendor [Vendor Management]
4. GATEWAY (Exclusive): Existing Contract?
   - Yes → TASK: Activate Under Existing SOW [Vendor Management]
   - No → SUB-PROCESS: New Vendor Onboarding
     - TASK: Vet Vendor [Vendor Management]
     - TASK: Negotiate Terms [Operations Manager]
     - TASK: Approve Budget [Finance]
     - TASK: Execute Contract [Vendor Management]
5. TASK (User): Issue Task Order [Operations Manager]
6. TASK (Send): Notify Vendor of Activation [Vendor Management]
7. TASK (User): Monitor Vendor Performance [GSOC Analyst]
8. TASK (User): Verify Deliverables [Operations Manager]
9. TASK (User): Process Payment [Finance]
10. TASK (User): Conduct Vendor Debrief [Vendor Management]
11. END: Vendor Engagement Complete

---

## Template 7: Mass Notification / Crisis Communication

**Description**: Process for issuing emergency notifications to clients and stakeholders.

**Lanes**: GSOC Analyst, Duty Manager, Comms Team, Client Services

**Process Flow**:
1. START: Crisis Event Detected (Signal Start Event)
2. TASK (User): Validate Event [GSOC Analyst]
3. GATEWAY (Exclusive): Confirmed Threat?
   - No → END: False Alarm Logged
   - Yes → Continue
4. TASK (User): Determine Impact Scope [GSOC Analyst]
5. TASK (User): Authorize Mass Notification [Duty Manager]
6. PARALLEL GATEWAY: Distribute
   - Path A: TASK (Script): Send SMS Alerts [Comms Team]
   - Path B: TASK (Script): Send Email Notifications [Comms Team]
   - Path C: TASK (User): Direct Phone Calls to Key Clients [Client Services]
7. PARALLEL GATEWAY: Merge
8. TASK (User): Monitor Acknowledgments [GSOC Analyst]
9. GATEWAY (Exclusive): All Acknowledged?
   - No → TASK: Re-attempt Contact [Client Services] → Loop
   - Yes → Continue
10. TASK (User): Issue Follow-Up Update [Comms Team]
11. TASK (Script): Document Event and Response [GSOC Analyst]
12. END: Communication Complete

---

## Common GSOC Roles for Lanes

| Role | Description |
|------|-------------|
| GSOC Analyst | Frontline monitoring, triage, case management |
| Duty Manager | Shift supervision, escalation authority |
| Senior Duty Manager | Senior escalation, critical decisions |
| Intel Analyst | Open source intelligence, threat assessment |
| Senior Intel Analyst | Intel review, strategic analysis |
| EP Team Lead | Executive protection planning and oversight |
| EP Agent | Protective operations field work |
| Client Services | Client communication, relationship management |
| Operations Manager | Operational oversight, vendor management |
| GSOC Manager | Overall GSOC management, approval authority |
| Comms Team | Crisis communications, mass notification |
| Vendor Management | Third-party vendor coordination |
| Finance | Budget approval, payment processing |
| Quality Assurance | Process compliance, audit |
