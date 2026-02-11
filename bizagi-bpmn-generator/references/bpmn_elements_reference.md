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
  xmlns:bpsim="http://www.bpsim.org/schemas/2.0"
  id="Definitions_1"
  targetNamespace="http://bpmn.io/schema/bpmn"
  exporter="Crisis24_PSG_BPMN_Generator"
  exporterVersion="2.0">

  <!-- Optional: Resource definitions (for simulation resource assignment) -->
  <resource name="GSOC Analyst" id="resource_GSOC_Analyst"/>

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

  <!-- Optional: BPSim 2.0 Simulation Data -->
  <relationship type="BPSimData">
    <extensionElements>
      <bpsim:BPSimData>
        <bpsim:Scenario id="S1" name="Scenario 1">
          <!-- Scenario parameters, element parameters, calendars -->
        </bpsim:Scenario>
      </bpsim:BPSimData>
    </extensionElements>
    <source>Definitions_1</source>
    <target>Definitions_1</target>
  </relationship>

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

---

## Resources and Performers

Resources represent named pools of people or systems that can be assigned to tasks. They are defined at the top level of the BPMN definitions and referenced from tasks via `<performer>` elements.

### Resource Definition (XML)

```xml
<definitions ...>
  <resource name="GSOC Analyst" id="resource_GSOC_Analyst"/>
  <resource name="Duty Manager" id="resource_Duty_Manager"/>

  <collaboration>...</collaboration>

  <process ...>
    <manualTask id="Task_1" name="Get Issue Description">
      <performer>
        <resourceRef>resource_GSOC_Analyst</resourceRef>
      </performer>
      <incoming>Flow_1</incoming>
      <outgoing>Flow_2</outgoing>
    </manualTask>
  </process>
</definitions>
```

### Resource JSON Schema

Resources are defined as a top-level `resources` array. Each element that needs a performer includes a `performer` field referencing a resource `id`:

```json
{
  "resources": [
    {"id": "resource_GSOC_Analyst", "name": "GSOC Analyst"},
    {"id": "resource_Duty_Manager", "name": "Duty Manager"}
  ],
  "elements": [
    {
      "id": "Task_1",
      "type": "manualTask",
      "name": "Get Issue Description",
      "lane": "Lane_Analyst",
      "performer": "resource_GSOC_Analyst"
    }
  ]
}
```

**Naming convention**: Resource IDs should use the format `resource_Role_Name` with underscores replacing spaces (e.g., `resource_Front_Office`, `resource_1st_Level_Support`).

---

## BPSim 2.0 Simulation Support

The generator supports embedding BPSim 2.0 simulation data directly in the BPMN XML file via the `<relationship type="BPSimData">` section. This allows Bizagi Modeler (and other BPSim-compatible tools) to run process simulations with timing, routing, resource, and cost parameters.

### XML Structure Overview

BPSim data is embedded inside a `<relationship>` element at the end of the `<definitions>`, after the `<bpmndi:BPMNDiagram>`:

```xml
<definitions xmlns:bpsim="http://www.bpsim.org/schemas/2.0" ...>
  <!-- resources, collaboration, process, diagram -->

  <relationship type="BPSimData">
    <extensionElements>
      <bpsim:BPSimData>
        <bpsim:Scenario id="S1" name="Scenario 1" author="Analyst Name">
          <bpsim:ScenarioParameters replication="3" baseTimeUnit="min">
            <bpsim:Start>
              <bpsim:DateTimeParameter value="2026-01-01T09:00:00"/>
            </bpsim:Start>
            <bpsim:Duration>
              <bpsim:DurationParameter value="PT40H"/>
            </bpsim:Duration>
          </bpsim:ScenarioParameters>

          <bpsim:ElementParameters elementRef="StartEvent_1">
            <!-- parameters for this element -->
          </bpsim:ElementParameters>

          <bpsim:Calendar id="C1" name="day-shift">
            <!-- iCalendar content -->
          </bpsim:Calendar>
        </bpsim:Scenario>

        <bpsim:Scenario id="S2" inherits="S1" name="Scenario 2">
          <!-- inherits S1 and overrides/adds parameters -->
        </bpsim:Scenario>
      </bpsim:BPSimData>
    </extensionElements>
    <source>Definitions_1</source>
    <target>Definitions_1</target>
  </relationship>
</definitions>
```

### Scenario Parameters

| Attribute | Type | Example | Description |
|-----------|------|---------|-------------|
| `replication` | integer | `3` | Number of simulation replications to run |
| `baseTimeUnit` | string | `min` | Time unit for all time values (`s`, `min`, `h`) |
| `baseResultFrequency` | ISO 8601 duration | `PT8H` | How often to collect intermediate results |
| `baseResultFrequencyCumul` | boolean | `true` | Whether results are cumulative |
| `seed` | integer | `12345` | Random seed for reproducibility |
| `traceOutput` | boolean | `false` | Enable detailed trace logging |

Child elements of `<ScenarioParameters>`:

| Element | Content | Description |
|---------|---------|-------------|
| `<Start>` | `<DateTimeParameter value="2026-01-01T09:00:00"/>` | Simulation start time |
| `<Duration>` | `<DurationParameter value="PT40H"/>` | Total simulation duration |
| `<Warmup>` | `<DurationParameter value="P7D"/>` | Warmup period (results discarded) |

### Scenario Inheritance

Scenarios can inherit from another scenario using the `inherits` attribute. The child scenario inherits all parameters and can override or add new ones:

```json
{
  "scenarios": [
    {"id": "S1", "name": "Control perspective", "scenarioParameters": {...}, "elementParameters": [...]},
    {"id": "S2", "inherits": "S1", "name": "Temporal perspective", "elementParameters": [...]}
  ]
}
```

### Element Parameters

Element parameters attach simulation data to specific BPMN elements by referencing their `id`. Each `<ElementParameters>` can contain one or more parameter perspectives:

```xml
<bpsim:ElementParameters elementRef="Task_Triage">
  <bpsim:TimeParameters>...</bpsim:TimeParameters>
  <bpsim:ControlParameters>...</bpsim:ControlParameters>
  <bpsim:ResourceParameters>...</bpsim:ResourceParameters>
  <bpsim:CostParameters>...</bpsim:CostParameters>
  <bpsim:PropertyParameters>...</bpsim:PropertyParameters>
</bpsim:ElementParameters>
```

### Time Parameters

Specify processing durations and timing for tasks and processes:

| Parameter | Use On | Description |
|-----------|--------|-------------|
| `processingTime` | Tasks | Time to complete the activity |
| `waitTime` | Tasks, Resources | Time waiting for resources |
| `transferTime` | Tasks | Time to transfer work item |
| `queueTime` | Tasks | Time spent in queue |
| `setupTime` | Tasks | Preparation time before processing |
| `validationTime` | Tasks | Time for validation/review |
| `reworkTime` | Tasks | Time for rework if needed |
| `lagTime` | Flows | Delay time on sequence flows |
| `duration` | Processes | Total process duration |
| `elapsedTime` | Processes | Wall-clock time for process |

Each time parameter can contain:
- `resultRequests` -- what statistics to collect: `"min"`, `"max"`, `"mean"`, `"count"`, `"sum"`
- `distribution` -- a distribution or fixed value for the parameter

```json
{
  "timeParameters": {
    "processingTime": {
      "resultRequests": ["min", "max", "mean"],
      "distribution": {
        "type": "truncatedNormal",
        "max": 1000,
        "mean": 20,
        "min": 0,
        "standardDeviation": 5
      }
    },
    "elapsedTime": {
      "resultRequests": ["min", "max", "mean"]
    }
  }
}
```

### Control Parameters

Govern routing, triggering, and flow probabilities:

| Parameter | Use On | Description |
|-----------|--------|-------------|
| `interTriggerTimer` | Start Events | Time between arrivals (triggering frequency) |
| `triggerCount` | Events | Count of triggers/activations |
| `probability` | Sequence Flows | Routing probability from gateways (0-100) |
| `condition` | Sequence Flows | Expression-based routing condition |

```json
{
  "controlParameters": {
    "interTriggerTimer": {
      "distribution": {"type": "triangular", "max": 30, "min": 10, "mode": 16}
    },
    "triggerCount": {
      "resultRequests": ["count"]
    },
    "probability": {
      "value": 60
    },
    "condition": {
      "expression": "getProperty('severity') > 3"
    }
  }
}
```

**Gateway routing probabilities**: Set `probability` on the **sequence flows** leaving an exclusive gateway. Values should sum to 100 across all outgoing flows:

```json
[
  {"elementRef": "Flow_High", "controlParameters": {"probability": {"value": 25}}},
  {"elementRef": "Flow_Medium", "controlParameters": {"probability": {"value": 45}}},
  {"elementRef": "Flow_Low", "controlParameters": {"probability": {"value": 30}}}
]
```

### Resource Parameters

Define resource quantities, assignments, and availability:

| Parameter | Use On | Description |
|-----------|--------|-------------|
| `quantity` | Resources | Number of resource units available |
| `selection` | Tasks | Expression to select a resource for a task |
| `availability` | Resources | When the resource is available |
| `role` | Resources | Role assignment |

```json
{
  "resourceParameters": {
    "quantity": {
      "values": [
        {"value": 0},
        {"value": 8, "validFor": "C1"},
        {"value": 4, "validFor": "C2"}
      ]
    },
    "selection": {
      "expression": "getResource('resource_GSOC_Analyst', 1)"
    }
  }
}
```

The `validFor` attribute references a Calendar ID, allowing resource quantities to vary by shift/schedule.

### Cost Parameters

Assign cost values to activities:

| Parameter | Description |
|-----------|-------------|
| `fixedCost` | One-time fixed cost per execution |
| `unitCost` | Cost per unit of processing time |

```json
{
  "costParameters": {
    "fixedCost": {"value": 50.0},
    "unitCost": {"value": 25.0, "resultRequests": ["sum"]}
  }
}
```

### Property Parameters

Define custom properties and queue metrics:

```json
{
  "propertyParameters": {
    "properties": [
      {
        "name": "noOfIssues",
        "type": "int",
        "distribution": {"type": "truncatedNormal", "max": 10, "mean": 2, "min": 1, "standardDeviation": 1}
      }
    ],
    "queueLength": {
      "resultRequests": ["mean"]
    }
  }
}
```

### Distribution Types

Distributions specify how values are sampled during simulation:

| JSON Type | XML Element | Parameters | Example |
|-----------|------------|------------|---------|
| `truncatedNormal` | `<TruncatedNormalDistribution>` | `max`, `mean`, `min`, `standardDeviation` | Processing times with bounded variation |
| `triangular` | `<TriangularDistribution>` | `max`, `min`, `mode` | Arrival rates with known min/max/peak |
| `normal` | `<NormalDistribution>` | `mean`, `standardDeviation` | Unbounded normal distribution |
| `uniform` | `<UniformDistribution>` | `max`, `min` | Equal probability across range |
| `poisson` | `<PoissonDistribution>` | `mean` | Event count distributions |
| `exponential` | `<ExponentialDistribution>` | `mean` | Time between random events |
| `negativeExponential` | `<NegativeExponentialDistribution>` | `mean` | Inter-arrival times |
| `erlang` | `<ErlangDistribution>` | `mean`, `k` | Sum of exponential stages |
| `gamma` | `<GammaDistribution>` | `shape`, `scale` | Flexible skewed distribution |
| `lognormal` | `<LogNormalDistribution>` | `mean`, `standardDeviation` | Right-skewed positive values |

Fixed-value parameter types:

| JSON Type | XML Element | Fields | Example |
|-----------|------------|--------|---------|
| `duration` | `<DurationParameter>` | `value` (ISO 8601) | `{"type": "duration", "value": "PT30M"}` |
| `floating` | `<FloatingParameter>` | `value` (number) | `{"type": "floating", "value": 0.73}` |
| `numeric` | `<NumericParameter>` | `value`, optional `validFor` | `{"type": "numeric", "value": 8, "validFor": "C1"}` |
| `dateTime` | `<DateTimeParameter>` | `value` (ISO 8601) | `{"type": "dateTime", "value": "2026-01-01T09:00:00"}` |
| `expression` | `<ExpressionParameter>` | `value` (XPath) | `{"type": "expression", "value": "getResource('res', 1)"}` |
| `boolean` | `<BooleanParameter>` | `value` | `{"type": "boolean", "value": true}` |
| `string` | `<StringParameter>` | `value` | `{"type": "string", "value": "high"}` |

### Calendar Definitions

Calendars define time-varying schedules using iCalendar format. Resources and parameters can reference calendars via the `validFor` attribute:

```json
{
  "calendars": [
    {
      "id": "C1",
      "name": "day-shift-6am-2pm",
      "icalendar": "BEGIN:VCALENDAR\nBEGIN:VEVENT\nDTSTART:20260101T060000\nDTEND:20260101T140000\nRRULE:FREQ=DAILY\nEND:VEVENT\nPRODID:BPMN Generator\nVERSION:2.0\nEND:VCALENDAR"
    },
    {
      "id": "C2",
      "name": "night-shift-10pm-6am",
      "icalendar": "BEGIN:VCALENDAR\nBEGIN:VEVENT\nDTSTART:20260101T220000\nDTEND:20260102T060000\nRRULE:FREQ=DAILY\nEND:VEVENT\nPRODID:BPMN Generator\nVERSION:2.0\nEND:VCALENDAR"
    }
  ]
}
```

Calendar-varying resource quantities allow different staffing levels per shift:

```json
{
  "elementRef": "resource_GSOC_Analyst",
  "resourceParameters": {
    "quantity": {
      "values": [
        {"value": 0},
        {"value": 8, "validFor": "C1"},
        {"value": 3, "validFor": "C2"}
      ]
    }
  }
}
```

### Complete Simulation JSON Example

This example matches the Loan Process v2.0.0 pattern from the Examples directory:

```json
{
  "processName": "Loan Approval Process",
  "processId": "Process_1",
  "lanes": [],
  "elements": [],
  "flows": [],
  "simulation": {
    "scenarios": [
      {
        "id": "default",
        "name": "Loan Process Simulation",
        "author": "Process Analyst",
        "scenarioParameters": {
          "replication": 3,
          "baseTimeUnit": "min",
          "baseResultFrequency": "PT8H",
          "baseResultFrequencyCumul": true,
          "start": "2026-01-01T09:00:00",
          "duration": "PT40H"
        },
        "elementParameters": [
          {
            "elementRef": "Process_1",
            "timeParameters": {
              "processingTime": {
                "resultRequests": ["min", "max", "mean", "count"]
              }
            },
            "controlParameters": {
              "triggerCount": {"resultRequests": ["count"]}
            }
          },
          {
            "elementRef": "StartEvent_1",
            "controlParameters": {
              "interTriggerTimer": {
                "distribution": {"type": "triangular", "max": 30, "min": 10, "mode": 16}
              },
              "triggerCount": {"resultRequests": ["count"]}
            }
          },
          {
            "elementRef": "Task_Review",
            "timeParameters": {
              "processingTime": {
                "distribution": {"type": "truncatedNormal", "max": 1000, "mean": 20, "min": 0, "standardDeviation": 1}
              }
            }
          },
          {
            "elementRef": "Flow_Approved",
            "controlParameters": {
              "probability": {"value": 73}
            }
          },
          {
            "elementRef": "Flow_Rejected",
            "controlParameters": {
              "probability": {"value": 27}
            }
          },
          {
            "elementRef": "EndEvent_1",
            "controlParameters": {
              "triggerCount": {"resultRequests": ["count"]}
            }
          }
        ]
      }
    ]
  }
}
```
