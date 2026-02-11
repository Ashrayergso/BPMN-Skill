# BPMN 2.0 Elements Reference for Bizagi Modeler Import

## XML Document Structure

Every BPMN 2.0 file for Bizagi Modeler import must follow this structure:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<definitions
  xmlns="http://www.omg.org/spec/BPMN/20100524/MODEL"
  xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI"
  xmlns:dc="http://www.omg.org/spec/DD/20100524/DC"
  xmlns:di="http://www.omg.org/spec/DD/20100524/DI"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  id="Definitions_1"
  targetNamespace="http://bpmn.io/schema/bpmn"
  exporter="Crisis24_BPMN_Generator"
  exporterVersion="1.0">

  <!-- Optional: Collaboration (required when using Pools) -->
  <collaboration id="Collaboration_1">
    <participant id="Participant_1" name="Process Name" processRef="Process_1" />
  </collaboration>

  <!-- Process Definition -->
  <process id="Process_1" name="Process Name" isExecutable="false">
    <!-- Lanes, Tasks, Events, Gateways, Sequence Flows -->
  </process>

  <!-- Diagram Interchange (visual layout) -->
  <bpmndi:BPMNDiagram id="BPMNDiagram_1">
    <bpmndi:BPMNPlane id="BPMNPlane_1" bpmnElement="Collaboration_1">
      <!-- Shape and Edge definitions with coordinates -->
    </bpmndi:BPMNPlane>
  </bpmndi:BPMNDiagram>

</definitions>
```

**Critical**: The `bpmnElement` attribute on `BPMNPlane` must reference the `Collaboration` id when pools are used, or the `Process` id when no pools/collaboration are used.

---

## Collaboration and Pools

When a process has a Pool (which is standard for Bizagi), wrap it in a `<collaboration>`:

```xml
<collaboration id="Collaboration_1">
  <participant id="Participant_Pool1" name="Incident Response Process" processRef="Process_1" />
</collaboration>
```

For **multiple pools** (inter-organization collaboration):

```xml
<collaboration id="Collaboration_1">
  <participant id="Participant_GSOC" name="GSOC" processRef="Process_GSOC" />
  <participant id="Participant_Client" name="Client Organization" processRef="Process_Client" />
  <messageFlow id="MsgFlow_1" name="Incident Notification" sourceRef="Task_Notify" targetRef="Task_Receive" />
</collaboration>
```

### Pool DI (Diagram Interchange)

```xml
<bpmndi:BPMNShape id="Participant_Pool1_di" bpmnElement="Participant_Pool1" isHorizontal="true">
  <dc:Bounds x="160" y="80" width="1200" height="500" />
</bpmndi:BPMNShape>
```

Pool width should accommodate all elements. Height = sum of all lane heights.

---

## Lanes (Swimlanes)

Lanes represent roles or departments within a Pool. Defined inside the `<process>`:

```xml
<process id="Process_1" name="Incident Response" isExecutable="false">
  <laneSet id="LaneSet_1">
    <lane id="Lane_Analyst" name="GSOC Analyst">
      <flowNodeRef>StartEvent_1</flowNodeRef>
      <flowNodeRef>Task_Triage</flowNodeRef>
      <flowNodeRef>Gateway_Severity</flowNodeRef>
    </lane>
    <lane id="Lane_DutyMgr" name="Duty Manager">
      <flowNodeRef>Task_Escalate</flowNodeRef>
      <flowNodeRef>Task_Approve</flowNodeRef>
    </lane>
    <lane id="Lane_Intel" name="Intel Team">
      <flowNodeRef>Task_Research</flowNodeRef>
      <flowNodeRef>EndEvent_1</flowNodeRef>
    </lane>
  </laneSet>
  <!-- elements referenced above go here -->
</process>
```

**Important**: Every flow node (task, event, gateway) MUST be referenced in exactly one `<flowNodeRef>` within a lane.

### Lane DI

```xml
<bpmndi:BPMNShape id="Lane_Analyst_di" bpmnElement="Lane_Analyst" isHorizontal="true">
  <dc:Bounds x="190" y="80" width="1170" height="167" />
</bpmndi:BPMNShape>
```

Lane x starts 30px after pool x. Lane width = pool width - 30. Lanes stack vertically within the pool.

---

## Events

### Start Events

| Type | XML Element | Bizagi Icon | Use Case |
|------|------------|-------------|----------|
| None | `<startEvent>` | Thin circle | Generic process start |
| Message | `<startEvent><messageEventDefinition/></startEvent>` | Envelope in circle | Process triggered by incoming message |
| Timer | `<startEvent><timerEventDefinition/></startEvent>` | Clock in circle | Scheduled/recurring process |
| Signal | `<startEvent><signalEventDefinition/></startEvent>` | Triangle in circle | Broadcast trigger |
| Conditional | `<startEvent><conditionalEventDefinition/></startEvent>` | Lines in circle | Condition-based trigger |

```xml
<!-- None Start Event -->
<startEvent id="StartEvent_1" name="Alert Received">
  <outgoing>Flow_1</outgoing>
</startEvent>

<!-- Message Start Event -->
<startEvent id="StartEvent_Msg" name="Email Alert Received">
  <messageEventDefinition id="MsgEvtDef_1" />
  <outgoing>Flow_1</outgoing>
</startEvent>

<!-- Timer Start Event -->
<startEvent id="StartEvent_Timer" name="Daily 0800 Check">
  <timerEventDefinition id="TimerEvtDef_1">
    <timeCycle>R/P1D</timeCycle>
  </timerEventDefinition>
  <outgoing>Flow_1</outgoing>
</startEvent>
```

### Intermediate Events

| Type | Catch/Throw | XML Element |
|------|-------------|-------------|
| Message Catch | Catch | `<intermediateCatchEvent><messageEventDefinition/></intermediateCatchEvent>` |
| Message Throw | Throw | `<intermediateThrowEvent><messageEventDefinition/></intermediateThrowEvent>` |
| Timer | Catch | `<intermediateCatchEvent><timerEventDefinition/></intermediateCatchEvent>` |
| Signal Catch | Catch | `<intermediateCatchEvent><signalEventDefinition/></intermediateCatchEvent>` |
| Signal Throw | Throw | `<intermediateThrowEvent><signalEventDefinition/></intermediateThrowEvent>` |
| Escalation Throw | Throw | `<intermediateThrowEvent><escalationEventDefinition/></intermediateThrowEvent>` |
| Link Catch | Catch | `<intermediateCatchEvent><linkEventDefinition name="LinkName"/></intermediateCatchEvent>` |
| Link Throw | Throw | `<intermediateThrowEvent><linkEventDefinition name="LinkName"/></intermediateThrowEvent>` |

```xml
<!-- Timer Intermediate (wait 30 minutes) -->
<intermediateCatchEvent id="Timer_Wait" name="Wait 30 Min">
  <incoming>Flow_5</incoming>
  <outgoing>Flow_6</outgoing>
  <timerEventDefinition id="TimerEvtDef_2">
    <timeDuration>PT30M</timeDuration>
  </timerEventDefinition>
</intermediateCatchEvent>
```

### Boundary Events (Attached to Tasks)

```xml
<!-- Error boundary event on a task -->
<boundaryEvent id="BoundaryEvt_Error" name="System Error" attachedToRef="Task_SendERP">
  <errorEventDefinition id="ErrEvtDef_1" />
  <outgoing>Flow_ErrorPath</outgoing>
</boundaryEvent>

<!-- Timer boundary event (non-interrupting) -->
<boundaryEvent id="BoundaryEvt_Timer" name="SLA Breach" attachedToRef="Task_Resolve" cancelActivity="false">
  <timerEventDefinition id="TimerBound_1">
    <timeDuration>PT4H</timeDuration>
  </timerEventDefinition>
  <outgoing>Flow_Escalation</outgoing>
</boundaryEvent>
```

### End Events

| Type | XML Element | Bizagi Icon |
|------|------------|-------------|
| None | `<endEvent>` | Thick circle |
| Message | `<endEvent><messageEventDefinition/></endEvent>` | Envelope in thick circle |
| Error | `<endEvent><errorEventDefinition/></endEvent>` | Lightning in thick circle |
| Terminate | `<endEvent><terminateEventDefinition/></endEvent>` | Filled thick circle |
| Signal | `<endEvent><signalEventDefinition/></endEvent>` | Triangle in thick circle |
| Escalation | `<endEvent><escalationEventDefinition/></endEvent>` | Arrow in thick circle |

```xml
<!-- None End Event -->
<endEvent id="EndEvent_1" name="Incident Resolved">
  <incoming>Flow_Final</incoming>
</endEvent>

<!-- Terminate End Event -->
<endEvent id="EndEvent_Term" name="Process Terminated">
  <incoming>Flow_Cancel</incoming>
  <terminateEventDefinition id="TermEvtDef_1" />
</endEvent>
```

### Event DI

All events use 36x36 bounds:
```xml
<bpmndi:BPMNShape id="StartEvent_1_di" bpmnElement="StartEvent_1">
  <dc:Bounds x="242" y="152" width="36" height="36" />
  <bpmndi:BPMNLabel>
    <dc:Bounds x="225" y="195" width="70" height="14" />
  </bpmndi:BPMNLabel>
</bpmndi:BPMNShape>
```

---

## Activities (Tasks)

### Task Types

| Type | XML Element | Bizagi Icon | Use Case |
|------|------------|-------------|----------|
| Abstract Task | `<task>` | None | Generic/unspecified |
| User Task | `<userTask>` | Person silhouette | Human-performed task in UI |
| Manual Task | `<manualTask>` | Hand | Physical task, no system |
| Service Task | `<serviceTask>` | Gear | Automated/system task |
| Script Task | `<scriptTask>` | Script page | Automated notification/script |
| Send Task | `<sendTask>` | Filled envelope | Send a message |
| Receive Task | `<receiveTask>` | Open envelope | Wait for message |
| Business Rule Task | `<businessRuleTask>` | Table | Decision table evaluation |

```xml
<!-- User Task -->
<userTask id="Task_Triage" name="Triage Incident">
  <incoming>Flow_1</incoming>
  <outgoing>Flow_2</outgoing>
</userTask>

<!-- Service Task -->
<serviceTask id="Task_AutoNotify" name="Send Auto-Notification">
  <incoming>Flow_3</incoming>
  <outgoing>Flow_4</outgoing>
</serviceTask>

<!-- Script Task -->
<scriptTask id="Task_LogEvent" name="Log Event in System">
  <incoming>Flow_5</incoming>
  <outgoing>Flow_6</outgoing>
</scriptTask>

<!-- Manual Task -->
<manualTask id="Task_PhoneCall" name="Call Client via Secure Line">
  <incoming>Flow_7</incoming>
  <outgoing>Flow_8</outgoing>
</manualTask>
```

### Sub-Processes

```xml
<!-- Embedded Sub-Process (expanded) -->
<subProcess id="SubProc_Investigation" name="Investigation Sub-Process">
  <incoming>Flow_10</incoming>
  <outgoing>Flow_11</outgoing>
  <startEvent id="SubStart_1" name="Investigation Start">
    <outgoing>SubFlow_1</outgoing>
  </startEvent>
  <userTask id="SubTask_1" name="Gather Intelligence">
    <incoming>SubFlow_1</incoming>
    <outgoing>SubFlow_2</outgoing>
  </userTask>
  <endEvent id="SubEnd_1" name="Investigation Complete">
    <incoming>SubFlow_2</incoming>
  </endEvent>
  <sequenceFlow id="SubFlow_1" sourceRef="SubStart_1" targetRef="SubTask_1" />
  <sequenceFlow id="SubFlow_2" sourceRef="SubTask_1" targetRef="SubEnd_1" />
</subProcess>

<!-- Collapsed Sub-Process (Call Activity / Reusable) -->
<callActivity id="CallAct_Notify" name="Client Notification Process" calledElement="Process_ClientNotify">
  <incoming>Flow_12</incoming>
  <outgoing>Flow_13</outgoing>
</callActivity>
```

### Task DI

All tasks use 100x80 bounds:
```xml
<bpmndi:BPMNShape id="Task_Triage_di" bpmnElement="Task_Triage">
  <dc:Bounds x="320" y="130" width="100" height="80" />
</bpmndi:BPMNShape>
```

---

## Gateways

| Type | XML Element | Bizagi Icon | Behavior |
|------|------------|-------------|----------|
| Exclusive (XOR) | `<exclusiveGateway>` | X in diamond | One path chosen |
| Inclusive (OR) | `<inclusiveGateway>` | O in diamond | One or more paths |
| Parallel (AND) | `<parallelGateway>` | + in diamond | All paths taken |
| Event-Based | `<eventBasedGateway>` | Pentagon in diamond | Wait for first event |
| Complex | `<complexGateway>` | * in diamond | Custom merge logic |

```xml
<!-- Exclusive Gateway (diverging) -->
<exclusiveGateway id="Gateway_Severity" name="Severity Level?">
  <incoming>Flow_2</incoming>
  <outgoing>Flow_High</outgoing>
  <outgoing>Flow_Medium</outgoing>
  <outgoing>Flow_Low</outgoing>
</exclusiveGateway>

<!-- Parallel Gateway (diverging) -->
<parallelGateway id="Gateway_Split" name="PA01">
  <incoming>Flow_10</incoming>
  <outgoing>Flow_PathA</outgoing>
  <outgoing>Flow_PathB</outgoing>
</parallelGateway>

<!-- Parallel Gateway (converging) -->
<parallelGateway id="Gateway_Join" name="PA02">
  <incoming>Flow_PathA_End</incoming>
  <incoming>Flow_PathB_End</incoming>
  <outgoing>Flow_AfterJoin</outgoing>
</parallelGateway>

<!-- Event-Based Gateway -->
<eventBasedGateway id="Gateway_EvtBased" name="Awaiting Response">
  <incoming>Flow_20</incoming>
  <outgoing>Flow_ToTimer</outgoing>
  <outgoing>Flow_ToMessage</outgoing>
</eventBasedGateway>
```

### Default Sequence Flow

For exclusive and inclusive gateways, specify a default path:

```xml
<exclusiveGateway id="Gateway_Approved" name="Approved?" default="Flow_Default">
  <incoming>Flow_In</incoming>
  <outgoing>Flow_Yes</outgoing>
  <outgoing>Flow_Default</outgoing>
</exclusiveGateway>
```

### Gateway DI

All gateways use 50x50 bounds:
```xml
<bpmndi:BPMNShape id="Gateway_Severity_di" bpmnElement="Gateway_Severity" isMarkerVisible="true">
  <dc:Bounds x="475" y="145" width="50" height="50" />
  <bpmndi:BPMNLabel>
    <dc:Bounds x="462" y="115" width="76" height="14" />
  </bpmndi:BPMNLabel>
</bpmndi:BPMNShape>
```

**Note**: `isMarkerVisible="true"` shows the X marker for exclusive gateways in Bizagi.

---

## Sequence Flows

```xml
<!-- Basic sequence flow -->
<sequenceFlow id="Flow_1" sourceRef="StartEvent_1" targetRef="Task_Triage" />

<!-- Conditional sequence flow (from gateway) -->
<sequenceFlow id="Flow_High" name="High" sourceRef="Gateway_Severity" targetRef="Task_Escalate">
  <conditionExpression xsi:type="tFormalExpression">severity == 'high'</conditionExpression>
</sequenceFlow>

<!-- Default sequence flow (visual slash marker in Bizagi) -->
<sequenceFlow id="Flow_Default" name="Other" sourceRef="Gateway_Severity" targetRef="Task_Standard" />
```

### Sequence Flow DI

```xml
<bpmndi:BPMNEdge id="Flow_1_di" bpmnElement="Flow_1">
  <di:waypoint x="278" y="170" />
  <di:waypoint x="320" y="170" />
</bpmndi:BPMNEdge>

<!-- Flow with label -->
<bpmndi:BPMNEdge id="Flow_High_di" bpmnElement="Flow_High">
  <di:waypoint x="500" y="145" />
  <di:waypoint x="500" y="90" />
  <di:waypoint x="580" y="90" />
  <bpmndi:BPMNLabel>
    <dc:Bounds x="510" y="103" width="25" height="14" />
  </bpmndi:BPMNLabel>
</bpmndi:BPMNEdge>
```

Waypoints define the path: minimum 2 points (straight line), add intermediate points for bends.

---

## Artifacts

### Text Annotation

```xml
<textAnnotation id="TextAnnotation_1">
  <text>Refer to SOP-001 for severity classification criteria</text>
</textAnnotation>
<association id="Association_1" sourceRef="Gateway_Severity" targetRef="TextAnnotation_1" />
```

### Data Object

```xml
<dataObjectReference id="DataObj_Report" name="Incident Report" dataObjectRef="DataObject_1" />
<dataObject id="DataObject_1" />
```

### Group

```xml
<group id="Group_1" categoryValueRef="CategoryValue_1" />
```

---

## Layout Calculation Guidelines

### Standard Element Sizes (Bizagi defaults)

| Element | Width | Height |
|---------|-------|--------|
| Event (Start/End/Intermediate) | 36 | 36 |
| Task | 100 | 80 |
| Gateway | 50 | 50 |
| Sub-Process (collapsed) | 100 | 80 |
| Sub-Process (expanded) | 350+ | 200+ |
| Pool (horizontal) | varies | sum of lanes |
| Lane (horizontal) | pool width - 30 | 150-200 |

### Spacing Rules

- Horizontal gap between elements: 60-80px
- Vertical center of elements should align with lane center
- Pool starts at x=160, y=80
- Lane label area: 30px wide on the left side of the pool
- First element in a lane starts at approximately x=240
- Gateway branches: vertical offset of 100-150px between paths

### Coordinate Calculation Formula

For a horizontal left-to-right flow with N elements in a lane:
- Element i x-position: `240 + (i * 160)`
- Element y-position (centered in lane): `lane_y + (lane_height / 2) - (element_height / 2)`

For sequence flow waypoints:
- Horizontal flow: source `(x + width, y + height/2)` to target `(x, y + height/2)`
- Flow going down from gateway: source `(gw_x + width/2, gw_y + height)` to next waypoint
- Flow going up from gateway: source `(gw_x + width/2, gw_y)` to next waypoint

---

## Extended Attributes (Post-Import in Bizagi)

Extended Attributes cannot be included in BPMN 2.0 XML. After importing, add these via the Bizagi Modeler UI. Recommended attributes for GSOC processes:

### Recommended Extended Attributes per Element Type

**Tasks:**
- SOP Reference (Text Box) — link to standard operating procedure
- Estimated Duration (Number) — minutes to complete
- System/Tool (Text Box) — which system is used (e.g., Salesforce, GSOC Dashboard)
- Priority Level (Single Selection: Critical, High, Medium, Low)
- Performers Table (Table: Role, Name, Contact)

**Gateways:**
- Decision Criteria (Text Area) — detailed decision logic
- Data Source (Text Box) — where decision data comes from

**Events:**
- Trigger Source (Text Box) — what system/person triggers this event
- SLA Timer (Number) — SLA in minutes if applicable

**Process-Level (Diagram Properties):**
- Process Owner (Text Box)
- Version (Text Box)
- Last Updated (Date)
- Compliance Requirements (Text Area)
- Related Processes (Text Area)

### How to Add in Bizagi

1. Right-click any element > Properties > Extended tab
2. Click "Add New Extended Attribute"
3. Enter name, description, select type
4. Once created, the attribute is available for ALL elements of that type in the model
5. Use the Share button to make an attribute available across different element types

### Extended Attribute Types Available in Bizagi

- Text Area (long text with line breaks, ~32,000 chars)
- Text Box (short text, no line breaks, ~32,000 chars)
- Number (with min/max range)
- Date
- Single Selection Options — Combo (dropdown)
- Single Selection Options — Radio (radio buttons)
- Multiple Selection Options (checkboxes)
- Boolean (Yes/No)
- Linked File (attach a document)
- Image
- Table (multi-column data entry)
- Linked URL

---

## Process Definition JSON Schema (for generator script)

```json
{
  "processName": "Incident Response Process",
  "processId": "Process_IncidentResponse",
  "lanes": [
    {
      "id": "Lane_Analyst",
      "name": "GSOC Analyst"
    },
    {
      "id": "Lane_DutyMgr",
      "name": "Duty Manager"
    }
  ],
  "elements": [
    {
      "id": "StartEvent_1",
      "type": "startEvent",
      "name": "Alert Received",
      "lane": "Lane_Analyst"
    },
    {
      "id": "Task_Triage",
      "type": "userTask",
      "name": "Triage Incident",
      "lane": "Lane_Analyst"
    },
    {
      "id": "Gateway_Severity",
      "type": "exclusiveGateway",
      "name": "Severity Level?",
      "lane": "Lane_Analyst",
      "default": "Flow_Low"
    },
    {
      "id": "Task_Escalate",
      "type": "userTask",
      "name": "Escalate to Duty Manager",
      "lane": "Lane_DutyMgr"
    },
    {
      "id": "EndEvent_1",
      "type": "endEvent",
      "name": "Incident Resolved",
      "lane": "Lane_DutyMgr"
    }
  ],
  "flows": [
    {
      "id": "Flow_1",
      "source": "StartEvent_1",
      "target": "Task_Triage"
    },
    {
      "id": "Flow_2",
      "source": "Task_Triage",
      "target": "Gateway_Severity"
    },
    {
      "id": "Flow_High",
      "source": "Gateway_Severity",
      "target": "Task_Escalate",
      "name": "High",
      "condition": "severity == 'high'"
    },
    {
      "id": "Flow_Low",
      "source": "Gateway_Severity",
      "target": "EndEvent_1",
      "name": "Low"
    }
  ],
  "extendedAttributeNotes": [
    "Add SOP Reference (Text Box) to all Tasks",
    "Add Estimated Duration (Number) to all Tasks",
    "Add Decision Criteria (Text Area) to all Gateways"
  ]
}
```
