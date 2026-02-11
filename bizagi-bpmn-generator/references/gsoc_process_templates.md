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

**Simulation Data (optional)**:

Resources:
- resource_GSOC_Analyst: GSOC Analyst (quantity: 8 day shift, 3 night shift)
- resource_Duty_Manager: Duty Manager (quantity: 2)
- resource_Intel_Team: Intel Team (quantity: 4)
- resource_Client_Services: Client Services (quantity: 3)

Scenario Parameters:
- Replication: 5, Base time unit: min, Duration: P7D (one week), Start: Monday 0800

Element Parameters:
- Start Event (Alert Received): InterTriggerTimer = Triangular(5, 15, 10) min
- Log Incident: ProcessingTime = TruncatedNormal(mean=5, sd=1, min=0, max=30) min
- Triage and Classify: ProcessingTime = TruncatedNormal(mean=8, sd=2, min=0, max=60) min
- Gateway "Severity Level?":
  - Critical/High path: Probability = 15
  - Medium path: Probability = 45
  - Low path: Probability = 40
- Escalate to Duty Manager: ProcessingTime = TruncatedNormal(mean=12, sd=3, min=0, max=120) min
- Conduct Threat Assessment: ProcessingTime = TruncatedNormal(mean=30, sd=8, min=0, max=240) min
- Notify Client: ProcessingTime = Duration(PT5M)
- Develop Response Plan: ProcessingTime = TruncatedNormal(mean=25, sd=5, min=0, max=180) min
- Gateway "Approved?": Yes = 80, No = 20
- Execute Response Plan: ProcessingTime = TruncatedNormal(mean=45, sd=15, min=0, max=480) min
- Document Resolution: ProcessingTime = TruncatedNormal(mean=15, sd=3, min=0, max=60) min
- End Events: TriggerCount = ResultRequest(count)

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

**Simulation Data (optional)**:

Resources:
- resource_Outgoing_Shift_Lead: Outgoing Shift Lead (quantity: 1)
- resource_Incoming_Shift_Lead: Incoming Shift Lead (quantity: 1)
- resource_GSOC_Manager: GSOC Manager (quantity: 1)

Scenario Parameters:
- Replication: 3, Base time unit: min, Duration: PT8H, Start: shift-end time

Element Parameters:
- Start Event (Timer): InterTriggerTimer = Duration(PT8H) (once per shift)
- Compile Shift Summary: ProcessingTime = TruncatedNormal(mean=15, sd=3, min=5, max=40) min
- Review Active Cases: ProcessingTime = TruncatedNormal(mean=10, sd=3, min=2, max=30) min
- Update Case Status: ProcessingTime = TruncatedNormal(mean=8, sd=2, min=2, max=20) min
- Prepare Handover Brief: ProcessingTime = TruncatedNormal(mean=10, sd=2, min=3, max=25) min
- Conduct Verbal Handover: ProcessingTime = TruncatedNormal(mean=20, sd=5, min=10, max=45) min
- Acknowledge Handover: ProcessingTime = Duration(PT2M)
- Gateway "Outstanding Critical Items?": Yes = 30, No = 70
- Brief GSOC Manager: ProcessingTime = TruncatedNormal(mean=10, sd=3, min=3, max=30) min
- Verify System Access: ProcessingTime = TruncatedNormal(mean=5, sd=1, min=2, max=15) min
- End Events: TriggerCount = ResultRequest(count)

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

---

## Common Simulation Patterns for GSOC Processes

### Arrival Rates (InterTriggerTimer on Start Events)

| Alert Type | Distribution | Parameters | Notes |
|------------|-------------|------------|-------|
| High-volume alerts | Triangular | min=1, mode=2, max=5 min | Automated feeds, sensors |
| Standard incidents | Triangular | min=10, mode=15, max=30 min | Phone/email reports |
| Low-frequency events | Duration | PT2H | Scheduled checks |
| Shift-based trigger | Duration | PT8H | Once per shift |
| Daily scheduled | Duration | P1D | Daily reports |

### Task Processing Times (typical GSOC)

| Task Category | Distribution | Parameters (minutes) |
|--------------|-------------|---------------------|
| Quick triage/classification | TruncatedNormal | mean=5, sd=2, min=0, max=30 |
| Incident logging | TruncatedNormal | mean=5, sd=1, min=1, max=20 |
| Detailed assessment | TruncatedNormal | mean=30, sd=8, min=5, max=120 |
| Report writing/documentation | TruncatedNormal | mean=45, sd=15, min=10, max=180 |
| Client notification (automated) | Duration | PT1M |
| Client notification (manual) | TruncatedNormal | mean=10, sd=3, min=2, max=30 |
| Manager review/approval | TruncatedNormal | mean=15, sd=5, min=3, max=60 |
| Intel research | TruncatedNormal | mean=60, sd=20, min=15, max=240 |
| Verbal handover/briefing | TruncatedNormal | mean=20, sd=5, min=10, max=45 |
| System verification | TruncatedNormal | mean=5, sd=1, min=1, max=15 |

### Gateway Probabilities (typical patterns)

| Gateway Type | Path | Probability |
|-------------|------|-------------|
| Severity triage | Critical | 10 |
| | High | 15 |
| | Medium | 40 |
| | Low | 35 |
| Approval gateway | Approved | 80 |
| | Rejected | 20 |
| Escalation decision | Escalate | 25 |
| | Handle locally | 75 |
| Threat confirmation | Confirmed | 60 |
| | False alarm | 40 |
| Outstanding items check | Yes (items pending) | 30 |
| | No (all clear) | 70 |

### Typical GSOC Staffing (Resource Quantities)

| Role | Day Shift | Night Shift | Weekend |
|------|-----------|-------------|---------|
| GSOC Analyst | 8 | 3 | 4 |
| Duty Manager | 2 | 1 | 1 |
| Intel Analyst | 4 | 1 | 2 |
| Client Services | 3 | 1 | 1 |
| EP Team Lead | 2 | 1 | 1 |
| Comms Team | 2 | 1 | 1 |

### Scenario Design Patterns

**Pattern 1: Single Scenario (Basic)**
One scenario with processing times and routing probabilities. Good for initial analysis.

**Pattern 2: Multi-Scenario with Inheritance**
Base scenario (S1) with control/routing parameters. Scenario S2 inherits S1 and adds time parameters. Scenario S3 inherits S1 and adds resource parameters with calendar-varying quantities. Matches the Technical Support v2.0.0 example pattern.

**Pattern 3: Shift-Based Analysis**
Define two calendars (day-shift C1, night-shift C2). Set different resource quantities per calendar using `validFor`. Run with warmup period to stabilize. Useful for staffing optimization.
