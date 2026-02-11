---
name: bizagi-bpmn-generator
description: Generate BPMN 2.0 XML files (.bpmn) with optional BPSim 2.0 simulation data for import into Bizagi Modeler Desktop for Crisis24 PSG GSOC processes. This skill should be used when creating, designing, or generating BPMN process models, workflow diagrams, or process definitions intended for use in Bizagi Modeler. Triggers include requests mentioning "Bizagi", "BPMN", "process model", "process diagram", "workflow", "GSOC process", "simulation", "BPSim", or any request to create importable process files for the Bizagi Modeler desktop application. Also use when the user wants to model security operations, incident management, executive protection, travel security, or any Crisis24 PSG operational process, including process simulation and scenario analysis.
---

# Bizagi BPMN Generator for Crisis24 PSG GSOC

## Purpose

This skill generates standards-compliant BPMN 2.0 XML files (`.bpmn`) with optional BPSim 2.0 simulation data that can be directly imported into the **Bizagi Modeler Desktop Application** via the Export/Import tab > Import > BPMN function. Each generated file includes full process definitions with pools, lanes, tasks, events, gateways, sequence flows, BPMN Diagram Interchange (DI) layout information, and optionally embedded simulation scenarios with timing, routing, resource, and cost parameters.

## When to Use

- Creating new GSOC process models for Crisis24 PSG operations
- Generating BPMN diagrams for security operations workflows
- Producing importable `.bpmn` files for Bizagi Modeler Desktop
- Modeling any operational process with proper BPMN 2.0 notation
- Adding BPSim 2.0 simulation data to process models for scenario analysis
- Defining resource allocations, processing times, and routing probabilities for simulation
- When the user says "create a process", "model a workflow", "Bizagi diagram", "simulate", or similar

## Workflow

### Step 1: Gather Process Requirements

Before generating any BPMN file, collect the following from the user:

1. **Process name** — the overall name (e.g., "Incident Response Process")
2. **Participants/Lanes** — the roles or departments involved (e.g., GSOC Analyst, Duty Manager, Intel Team, Client Services)
3. **Process steps** — the sequential tasks, decisions, and events
4. **Decision points** — any gateways where the flow branches
5. **Start/End conditions** — what triggers the process and what constitutes completion
6. **Sub-processes** — any tasks that should be modeled as sub-processes
7. **Extended attributes notes** — any custom documentation fields (added manually in Bizagi after import)
8. **Resources** (optional) — named resource pools with quantities (e.g., "GSOC Analyst: 8 agents per shift")
9. **Resource assignments** (optional) — which resource performs which task
10. **Simulation parameters** (optional) — if the user wants simulation data:
    a. Scenario configuration: replication count, time unit, simulation duration, start time
    b. Arrival rates: inter-trigger timing for start events (distribution type or fixed interval)
    c. Processing times: for each task (distribution type with parameters, or fixed duration)
    d. Routing probabilities: for sequence flows from exclusive/inclusive gateways (must sum to 100)
    e. Calendars: shift schedules for time-varying resource quantities or arrival rates

If the user provides a natural language description, decompose it into these components.

### Step 2: Read the Reference Documentation

Before generating the BPMN XML, read the reference files for element specifications, simulation parameters, and GSOC templates:

```
view /mnt/skills/user/bizagi-bpmn-generator/references/bpmn_elements_reference.md
view /mnt/skills/user/bizagi-bpmn-generator/references/gsoc_process_templates.md
```

The elements reference includes complete BPSim 2.0 documentation covering distribution types, parameter perspectives (Time, Control, Resource, Cost, Property), calendar definitions, scenario inheritance, and the full simulation JSON schema.

### Step 3: Generate the BPMN 2.0 XML File

Use the Python generator script:

```bash
python3 /mnt/skills/user/bizagi-bpmn-generator/scripts/generate_bpmn.py \
  --output /home/claude/process_name.bpmn \
  --definition /home/claude/process_def.json
```

First create a process definition JSON file following the schema documented in the references. Include the optional `resources` and `simulation` top-level keys if simulation data is needed. The script handles ID generation, layout calculations, XML structure, and BPSim generation automatically.

Alternatively, for simple processes without simulation, write BPMN XML directly following the structure templates in the reference documentation.

### Step 4: Validate and Deliver

1. Run `python3 -c "import xml.etree.ElementTree as ET; ET.parse('/home/claude/output.bpmn')"` to validate XML
2. Copy the `.bpmn` file to `/mnt/user-data/outputs/`
3. Provide the user with Bizagi import instructions
4. If simulation data was included, inform the user about:
   - Number of scenarios generated and their names
   - Which elements have simulation parameters configured
   - How to run the simulation in Bizagi (Simulation tab after import)

## Import Instructions for Users

After receiving the `.bpmn` file:

1. Open **Bizagi Modeler Desktop Application**
2. Navigate to the **Export/Import** tab on the ribbon
3. In the **Import** group, click **BPMN**
4. Browse and select the `.bpmn` file, click **Open**
5. The diagram loads — edit, document, and enhance with Extended Attributes
6. Add Extended Attributes: right-click any element > Properties > Extended tab > Add New Extended Attribute
7. If simulation data is included, navigate to the **Simulation** tab to view/run scenarios
8. Save in Bizagi's native `.bpm` format

## Key Constraints

- **Extended Attributes are NOT preserved in BPMN 2.0 XML** — they must be added manually in Bizagi Modeler after import. Recommended attributes are documented as XML comments in the generated file.
- **BPMN DI is required** — all generated files include `<bpmndi:BPMNDiagram>` sections with coordinates for proper visual rendering.
- **Supported import formats**: Bizagi supports BPMN 2.0 XML (`.bpmn`) and XPDL 2.2. This skill generates BPMN 2.0.
- Task icons/markers appear automatically in Bizagi based on the XML element type (e.g., `<userTask>` shows the person icon, `<scriptTask>` shows the script icon).
- **BPSim simulation data is optional** — processes work without it. Only include when the user explicitly requests simulation or scenario analysis.
- **BPSim 2.0 namespace** must be `http://www.bpsim.org/schemas/2.0` — the generator handles this automatically.
- **Resources** are BPMN standard elements defined at the `<definitions>` level and referenced in tasks via `<performer>`. They can optionally have simulation parameters (quantity, availability) in the BPSim section.
- **Gateway routing probabilities** should sum to 100 across all outgoing sequence flows from an exclusive/inclusive gateway.

## BPMN Naming Conventions (Bizagi Best Practices)

- **Pool**: Named after the process (e.g., "Incident Response Process")
- **Lanes**: Named after roles/departments (e.g., "GSOC Analyst", "Duty Manager")
- **Tasks**: Verb + Object (e.g., "Assess Threat Level", "Notify Client")
- **Gateways (diverging)**: Question format (e.g., "Severity Level?", "Approved?")
- **Gateways (converging)**: Type prefix + number (e.g., "EX01", "PA01")
- **Start Events**: Trigger description (e.g., "Alert Received")
- **End Events**: End state (e.g., "Incident Resolved", "Case Closed")
- **Sequence Flows from gateways**: Condition labels (e.g., "Yes", "No", "High", "Low")
- **Resources**: `resource_Role_Name` format (e.g., "resource_GSOC_Analyst", "resource_Duty_Manager")
