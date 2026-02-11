#!/usr/bin/env python3
"""
BPMN 2.0 XML Generator for Bizagi Modeler Desktop Import.
Generates .bpmn files with full DI layout and optional BPSim 2.0 simulation data.

Usage:
    python3 generate_bpmn.py --output output.bpmn --definition process_def.json
"""

import json
import sys
import argparse
import xml.etree.ElementTree as ET
from xml.dom import minidom

# Namespaces
BPMN = 'http://www.omg.org/spec/BPMN/20100524/MODEL'
BPMNDI = 'http://www.omg.org/spec/BPMN/20100524/DI'
DC = 'http://www.omg.org/spec/DD/20100524/DC'
DI = 'http://www.omg.org/spec/DD/20100524/DI'
XSI = 'http://www.w3.org/2001/XMLSchema-instance'
BPSIM = 'http://www.bpsim.org/schemas/2.0'

# Register namespaces
ET.register_namespace('', BPMN)
ET.register_namespace('bpmndi', BPMNDI)
ET.register_namespace('dc', DC)
ET.register_namespace('di', DI)
ET.register_namespace('xsi', XSI)
ET.register_namespace('bpsim', BPSIM)

# Layout constants
EVENT_SIZE = 36
TASK_W, TASK_H = 100, 80
GW_SIZE = 50
POOL_X, POOL_Y = 160, 80
LANE_LABEL_W = 30
LANE_H = 180
H_GAP = 70

EVENT_TYPES = {'startEvent', 'endEvent', 'intermediateCatchEvent', 'intermediateThrowEvent', 'boundaryEvent'}
TASK_TYPES = {'task', 'userTask', 'manualTask', 'serviceTask', 'scriptTask', 'sendTask', 'receiveTask', 'businessRuleTask'}
GW_TYPES = {'exclusiveGateway', 'inclusiveGateway', 'parallelGateway', 'eventBasedGateway', 'complexGateway'}
SUBPROC_TYPES = {'subProcess', 'callActivity'}

EVT_DEFS = {
    'message': 'messageEventDefinition', 'timer': 'timerEventDefinition',
    'signal': 'signalEventDefinition', 'error': 'errorEventDefinition',
    'escalation': 'escalationEventDefinition', 'terminate': 'terminateEventDefinition',
    'conditional': 'conditionalEventDefinition', 'compensation': 'compensationEventDefinition',
    'link': 'linkEventDefinition', 'cancel': 'cancelEventDefinition',
}

# camelCase to PascalCase mapping for BPSim time parameter names
TIME_PARAM_MAP = {
    'processingTime': 'ProcessingTime', 'waitTime': 'WaitTime',
    'transferTime': 'TransferTime', 'queueTime': 'QueueTime',
    'setupTime': 'SetupTime', 'validationTime': 'ValidationTime',
    'reworkTime': 'ReworkTime', 'lagTime': 'LagTime',
    'duration': 'Duration', 'elapsedTime': 'ElapsedTime',
}


def b(tag):
    """BPMN namespace tag."""
    return '{%s}%s' % (BPMN, tag)


def di_tag(tag):
    """BPMNDI namespace tag."""
    return '{%s}%s' % (BPMNDI, tag)


def dc_tag(tag):
    """DC namespace tag."""
    return '{%s}%s' % (DC, tag)


def di_wp(tag):
    """DI namespace tag."""
    return '{%s}%s' % (DI, tag)


def bpsim_tag(tag):
    """BPSim namespace tag."""
    return '{%s}%s' % (BPSIM, tag)


def elem_size(etype):
    if etype in EVENT_TYPES:
        return EVENT_SIZE, EVENT_SIZE
    elif etype in TASK_TYPES:
        return TASK_W, TASK_H
    elif etype in GW_TYPES:
        return GW_SIZE, GW_SIZE
    elif etype in SUBPROC_TYPES:
        return 350, 200
    return TASK_W, TASK_H


def calc_layout(defn):
    """Calculate positions for all elements."""
    lanes = defn.get('lanes', [])
    elements = defn.get('elements', [])
    flows = defn.get('flows', [])
    num_lanes = max(len(lanes), 1)
    pool_h = num_lanes * LANE_H

    # Build flow graph for ordering
    outgoing = {}
    for f in flows:
        outgoing.setdefault(f['source'], []).append(f['target'])

    # Group elements by lane
    lane_elems = {la['id']: [] for la in lanes}
    for el in elements:
        lid = el.get('lane', '')
        if lid in lane_elems:
            lane_elems[lid].append(el)

    # BFS ordering from start events
    visited, order, queue = set(), [], []
    for e in elements:
        if 'start' in e['type'].lower():
            queue.append(e['id'])
    if not queue and elements:
        queue = [elements[0]['id']]

    while queue:
        cur = queue.pop(0)
        if cur in visited:
            continue
        visited.add(cur)
        order.append(cur)
        for tgt in outgoing.get(cur, []):
            if tgt not in visited:
                queue.append(tgt)
    for e in elements:
        if e['id'] not in visited:
            order.append(e['id'])

    elem_order = {eid: i for i, eid in enumerate(order)}
    for lid in lane_elems:
        lane_elems[lid].sort(key=lambda e: elem_order.get(e['id'], 999))

    max_count = max((len(v) for v in lane_elems.values()), default=1)
    pool_w = max(1000, LANE_LABEL_W + 80 + max_count * (TASK_W + H_GAP) + 80)

    positions = {}
    lane_info = {}

    for idx, lane in enumerate(lanes):
        lid = lane['id']
        ly = POOL_Y + idx * LANE_H
        lane_info[lid] = {
            'x': POOL_X + LANE_LABEL_W, 'y': ly,
            'width': pool_w - LANE_LABEL_W, 'height': LANE_H,
        }
        center_y = ly + LANE_H / 2
        for ei, el in enumerate(lane_elems.get(lid, [])):
            ew, eh = elem_size(el['type'])
            ex = POOL_X + LANE_LABEL_W + 60 + ei * (TASK_W + H_GAP)
            ey = center_y - eh / 2
            positions[el['id']] = {'x': ex, 'y': ey, 'w': ew, 'h': eh}

    return positions, lane_info, pool_w, pool_h


# === BPSim 2.0 Builder Functions ===

def build_distribution(parent, dist):
    """Build a BPSim distribution or parameter value element."""
    dtype = dist.get('type', '')

    if dtype == 'truncatedNormal':
        el = ET.SubElement(parent, bpsim_tag('TruncatedNormalDistribution'))
        for attr in ['max', 'mean', 'min', 'standardDeviation']:
            if dist.get(attr) is not None:
                el.set(attr, str(dist[attr]))
    elif dtype == 'triangular':
        el = ET.SubElement(parent, bpsim_tag('TriangularDistribution'))
        for attr in ['max', 'min', 'mode']:
            if dist.get(attr) is not None:
                el.set(attr, str(dist[attr]))
    elif dtype == 'normal':
        el = ET.SubElement(parent, bpsim_tag('NormalDistribution'))
        for attr in ['mean', 'standardDeviation']:
            if dist.get(attr) is not None:
                el.set(attr, str(dist[attr]))
    elif dtype == 'uniform':
        el = ET.SubElement(parent, bpsim_tag('UniformDistribution'))
        for attr in ['max', 'min']:
            if dist.get(attr) is not None:
                el.set(attr, str(dist[attr]))
    elif dtype == 'poisson':
        el = ET.SubElement(parent, bpsim_tag('PoissonDistribution'))
        if dist.get('mean') is not None:
            el.set('mean', str(dist['mean']))
    elif dtype == 'exponential':
        el = ET.SubElement(parent, bpsim_tag('ExponentialDistribution'))
        if dist.get('mean') is not None:
            el.set('mean', str(dist['mean']))
    elif dtype == 'erlang':
        el = ET.SubElement(parent, bpsim_tag('ErlangDistribution'))
        for attr in ['mean', 'k']:
            if dist.get(attr) is not None:
                el.set(attr, str(dist[attr]))
    elif dtype == 'gamma':
        el = ET.SubElement(parent, bpsim_tag('GammaDistribution'))
        for attr in ['shape', 'scale']:
            if dist.get(attr) is not None:
                el.set(attr, str(dist[attr]))
    elif dtype == 'lognormal':
        el = ET.SubElement(parent, bpsim_tag('LogNormalDistribution'))
        for attr in ['mean', 'standardDeviation']:
            if dist.get(attr) is not None:
                el.set(attr, str(dist[attr]))
    elif dtype == 'negativeExponential':
        el = ET.SubElement(parent, bpsim_tag('NegativeExponentialDistribution'))
        if dist.get('mean') is not None:
            el.set('mean', str(dist['mean']))
    elif dtype == 'duration':
        el = ET.SubElement(parent, bpsim_tag('DurationParameter'))
        el.set('value', str(dist['value']))
        if dist.get('validFor'):
            el.set('validFor', dist['validFor'])
    elif dtype == 'floating':
        el = ET.SubElement(parent, bpsim_tag('FloatingParameter'))
        el.set('value', str(dist['value']))
        if dist.get('validFor'):
            el.set('validFor', dist['validFor'])
    elif dtype == 'numeric':
        el = ET.SubElement(parent, bpsim_tag('NumericParameter'))
        el.set('value', str(dist['value']))
        if dist.get('validFor'):
            el.set('validFor', dist['validFor'])
    elif dtype == 'dateTime':
        el = ET.SubElement(parent, bpsim_tag('DateTimeParameter'))
        el.set('value', str(dist['value']))
    elif dtype == 'expression':
        el = ET.SubElement(parent, bpsim_tag('ExpressionParameter'))
        el.set('value', str(dist['value']))
    elif dtype == 'boolean':
        el = ET.SubElement(parent, bpsim_tag('BooleanParameter'))
        el.set('value', str(dist['value']).lower())
    elif dtype == 'string':
        el = ET.SubElement(parent, bpsim_tag('StringParameter'))
        el.set('value', str(dist['value']))
    elif dtype == 'enum':
        el = ET.SubElement(parent, bpsim_tag('EnumParameter'))
        for v in dist.get('values', []):
            g = ET.SubElement(el, bpsim_tag('EnumValue'))
            g.set('value', str(v))


def build_scenario_params(parent, sp):
    """Build <bpsim:ScenarioParameters> element."""
    params = ET.SubElement(parent, bpsim_tag('ScenarioParameters'))

    # Attributes
    if sp.get('replication') is not None:
        params.set('replication', str(sp['replication']))
    if sp.get('baseTimeUnit'):
        params.set('baseTimeUnit', sp['baseTimeUnit'])
    if sp.get('baseResultFrequency'):
        params.set('baseResultFrequency', sp['baseResultFrequency'])
    if sp.get('baseResultFrequencyCumul') is not None:
        params.set('baseResultFrequencyCumul', str(sp['baseResultFrequencyCumul']).lower())
    if sp.get('seed') is not None:
        params.set('seed', str(sp['seed']))
    if sp.get('traceOutput') is not None:
        params.set('traceOutput', str(sp['traceOutput']).lower())

    # Child elements
    if sp.get('start'):
        start_el = ET.SubElement(params, bpsim_tag('Start'))
        dt = ET.SubElement(start_el, bpsim_tag('DateTimeParameter'))
        dt.set('value', sp['start'])

    if sp.get('duration'):
        dur_el = ET.SubElement(params, bpsim_tag('Duration'))
        dp = ET.SubElement(dur_el, bpsim_tag('DurationParameter'))
        dp.set('value', sp['duration'])

    if sp.get('warmup'):
        wu_el = ET.SubElement(params, bpsim_tag('Warmup'))
        dp = ET.SubElement(wu_el, bpsim_tag('DurationParameter'))
        dp.set('value', sp['warmup'])


def build_time_params(parent, tp):
    """Build <bpsim:TimeParameters> element."""
    time_el = ET.SubElement(parent, bpsim_tag('TimeParameters'))

    for param_name, pascal_name in TIME_PARAM_MAP.items():
        param_data = tp.get(param_name)
        if not param_data:
            continue

        param_el = ET.SubElement(time_el, bpsim_tag(pascal_name))

        # ResultRequest children
        for rr in param_data.get('resultRequests', []):
            rr_el = ET.SubElement(param_el, bpsim_tag('ResultRequest'))
            rr_el.text = rr

        # Distribution
        if param_data.get('distribution'):
            build_distribution(param_el, param_data['distribution'])


def build_control_params(parent, cp):
    """Build <bpsim:ControlParameters> element."""
    ctrl_el = ET.SubElement(parent, bpsim_tag('ControlParameters'))

    if cp.get('interTriggerTimer'):
        itt = cp['interTriggerTimer']
        itt_el = ET.SubElement(ctrl_el, bpsim_tag('InterTriggerTimer'))
        if itt.get('distribution'):
            build_distribution(itt_el, itt['distribution'])
        for cv in itt.get('calendarValues', []):
            fp = ET.SubElement(itt_el, bpsim_tag('FloatingParameter'))
            fp.set('value', str(cv['value']))
            if cv.get('validFor'):
                fp.set('validFor', cv['validFor'])

    if cp.get('triggerCount'):
        tc = cp['triggerCount']
        tc_el = ET.SubElement(ctrl_el, bpsim_tag('TriggerCount'))
        for rr in tc.get('resultRequests', []):
            rr_el = ET.SubElement(tc_el, bpsim_tag('ResultRequest'))
            rr_el.text = rr
        if tc.get('value') is not None:
            np = ET.SubElement(tc_el, bpsim_tag('NumericParameter'))
            np.set('value', str(tc['value']))

    if cp.get('probability'):
        prob = cp['probability']
        prob_el = ET.SubElement(ctrl_el, bpsim_tag('Probability'))
        if prob.get('distribution'):
            build_distribution(prob_el, prob['distribution'])
        elif prob.get('value') is not None:
            fp = ET.SubElement(prob_el, bpsim_tag('FloatingParameter'))
            fp.set('value', str(prob['value']))

    if cp.get('condition'):
        cond = cp['condition']
        cond_el = ET.SubElement(ctrl_el, bpsim_tag('Condition'))
        ep = ET.SubElement(cond_el, bpsim_tag('ExpressionParameter'))
        ep.set('value', cond['expression'])


def build_resource_params(parent, rp):
    """Build <bpsim:ResourceParameters> element."""
    res_el = ET.SubElement(parent, bpsim_tag('ResourceParameters'))

    if rp.get('quantity'):
        qty = rp['quantity']
        qty_el = ET.SubElement(res_el, bpsim_tag('Quantity'))
        for v in qty.get('values', []):
            np = ET.SubElement(qty_el, bpsim_tag('NumericParameter'))
            np.set('value', str(v['value']))
            if v.get('validFor'):
                np.set('validFor', v['validFor'])

    if rp.get('selection'):
        sel = rp['selection']
        sel_el = ET.SubElement(res_el, bpsim_tag('Selection'))
        ep = ET.SubElement(sel_el, bpsim_tag('ExpressionParameter'))
        ep.set('value', sel['expression'])

    if rp.get('availability'):
        avail = rp['availability']
        avail_el = ET.SubElement(res_el, bpsim_tag('Availability'))
        if avail.get('distribution'):
            build_distribution(avail_el, avail['distribution'])

    if rp.get('role'):
        role_data = rp['role']
        role_el = ET.SubElement(res_el, bpsim_tag('Role'))
        for v in role_data.get('values', []):
            build_distribution(role_el, v)


def build_cost_params(parent, cp):
    """Build <bpsim:CostParameters> element."""
    cost_el = ET.SubElement(parent, bpsim_tag('CostParameters'))

    if cp.get('fixedCost'):
        fc = cp['fixedCost']
        fc_el = ET.SubElement(cost_el, bpsim_tag('FixedCost'))
        for rr in fc.get('resultRequests', []):
            rr_el = ET.SubElement(fc_el, bpsim_tag('ResultRequest'))
            rr_el.text = rr
        if fc.get('value') is not None:
            fp = ET.SubElement(fc_el, bpsim_tag('FloatingParameter'))
            fp.set('value', str(fc['value']))

    if cp.get('unitCost'):
        uc = cp['unitCost']
        uc_el = ET.SubElement(cost_el, bpsim_tag('UnitCost'))
        for rr in uc.get('resultRequests', []):
            rr_el = ET.SubElement(uc_el, bpsim_tag('ResultRequest'))
            rr_el.text = rr
        if uc.get('value') is not None:
            fp = ET.SubElement(uc_el, bpsim_tag('FloatingParameter'))
            fp.set('value', str(uc['value']))


def build_property_params(parent, pp):
    """Build <bpsim:PropertyParameters> element."""
    prop_el = ET.SubElement(parent, bpsim_tag('PropertyParameters'))

    for prop in pp.get('properties', []):
        p = ET.SubElement(prop_el, bpsim_tag('Property'))
        p.set('name', prop['name'])
        if prop.get('type'):
            p.set('type', prop['type'])
        if prop.get('distribution'):
            build_distribution(p, prop['distribution'])

    if pp.get('queueLength'):
        ql = pp['queueLength']
        ql_el = ET.SubElement(prop_el, bpsim_tag('QueueLength'))
        for rr in ql.get('resultRequests', []):
            rr_el = ET.SubElement(ql_el, bpsim_tag('ResultRequest'))
            rr_el.text = rr


def build_element_params(parent, ep):
    """Build <bpsim:ElementParameters> element."""
    elem_params = ET.SubElement(parent, bpsim_tag('ElementParameters'))
    elem_params.set('elementRef', ep['elementRef'])

    if ep.get('timeParameters'):
        build_time_params(elem_params, ep['timeParameters'])
    if ep.get('controlParameters'):
        build_control_params(elem_params, ep['controlParameters'])
    if ep.get('resourceParameters'):
        build_resource_params(elem_params, ep['resourceParameters'])
    if ep.get('costParameters'):
        build_cost_params(elem_params, ep['costParameters'])
    if ep.get('propertyParameters'):
        build_property_params(elem_params, ep['propertyParameters'])


def build_bpsim(root, defn):
    """Build the BPSim 2.0 relationship section if simulation data is present."""
    sim = defn.get('simulation')
    if not sim:
        return

    scenarios = sim.get('scenarios', [])
    if not scenarios:
        return

    defs_id = root.get('id')

    # <relationship type="BPSimData">
    rel = ET.SubElement(root, b('relationship'))
    rel.set('type', 'BPSimData')

    ext = ET.SubElement(rel, b('extensionElements'))
    bpsim_data = ET.SubElement(ext, bpsim_tag('BPSimData'))

    for sc in scenarios:
        scenario = ET.SubElement(bpsim_data, bpsim_tag('Scenario'))
        scenario.set('id', sc['id'])
        scenario.set('name', sc['name'])
        if sc.get('author'):
            scenario.set('author', sc['author'])
        if sc.get('inherits'):
            scenario.set('inherits', sc['inherits'])

        # ScenarioParameters
        sp = sc.get('scenarioParameters')
        if sp:
            build_scenario_params(scenario, sp)

        # ElementParameters
        for ep in sc.get('elementParameters', []):
            build_element_params(scenario, ep)

        # Calendars
        for cal in sc.get('calendars', []):
            cal_elem = ET.SubElement(scenario, bpsim_tag('Calendar'))
            cal_elem.set('id', cal['id'])
            cal_elem.set('name', cal['name'])
            cal_elem.text = cal.get('icalendar', '')

    # source and target
    src = ET.SubElement(rel, b('source'))
    src.text = defs_id
    tgt = ET.SubElement(rel, b('target'))
    tgt.text = defs_id


def build_xml(defn):
    """Build the complete BPMN 2.0 XML with optional BPSim simulation data."""
    pname = defn.get('processName', 'Process')
    pid = defn.get('processId', 'Process_1')
    lanes = defn.get('lanes', [])
    elements = defn.get('elements', [])
    flows = defn.get('flows', [])
    ext_notes = defn.get('extendedAttributeNotes', [])

    positions, lane_info, pool_w, pool_h = calc_layout(defn)

    # Root
    root = ET.Element(b('definitions'))
    root.set('id', 'Definitions_1')
    root.set('targetNamespace', 'http://bpmn.io/schema/bpmn')
    root.set('exporter', 'Crisis24_PSG_BPMN_Generator')
    root.set('exporterVersion', '2.0')

    # Resource definitions (top-level, before collaboration and process)
    resources = defn.get('resources', [])
    for res in resources:
        res_elem = ET.SubElement(root, b('resource'))
        res_elem.set('name', res['name'])
        res_elem.set('id', res['id'])

    # Collaboration
    collab = ET.SubElement(root, b('collaboration'))
    collab.set('id', 'Collaboration_1')
    part = ET.SubElement(collab, b('participant'))
    part.set('id', 'Participant_1')
    part.set('name', pname)
    part.set('processRef', pid)

    # Message flows between pools (for multi-pool collaborations)
    for mf in defn.get('messageFlows', []):
        mf_elem = ET.SubElement(collab, b('messageFlow'))
        mf_elem.set('id', mf['id'])
        if mf.get('name'):
            mf_elem.set('name', mf['name'])
        mf_elem.set('sourceRef', mf['source'])
        mf_elem.set('targetRef', mf['target'])
        if mf.get('messageRef'):
            mf_elem.set('messageRef', mf['messageRef'])

    # Process
    proc = ET.SubElement(root, b('process'))
    proc.set('id', pid)
    proc.set('name', pname)
    proc.set('isExecutable', 'false')

    # LaneSet
    if lanes:
        ls = ET.SubElement(proc, b('laneSet'))
        ls.set('id', 'LaneSet_1')
        for lane in lanes:
            la = ET.SubElement(ls, b('lane'))
            la.set('id', lane['id'])
            la.set('name', lane['name'])
            for el in elements:
                if el.get('lane') == lane['id']:
                    ref = ET.SubElement(la, b('flowNodeRef'))
                    ref.text = el['id']

    # Build flow maps
    inc_map, out_map = {}, {}
    for f in flows:
        out_map.setdefault(f['source'], []).append(f['id'])
        inc_map.setdefault(f['target'], []).append(f['id'])

    # Flow elements
    for el in elements:
        etype = el['type']
        node = ET.SubElement(proc, b(etype))
        node.set('id', el['id'])
        if el.get('name'):
            node.set('name', el['name'])
        if el.get('default'):
            node.set('default', el['default'])
        if etype in GW_TYPES and el.get('gatewayDirection'):
            node.set('gatewayDirection', el['gatewayDirection'])
        if etype == 'boundaryEvent' and el.get('attachedTo'):
            node.set('attachedToRef', el['attachedTo'])
            if el.get('cancelActivity') is not None:
                node.set('cancelActivity', str(el['cancelActivity']).lower())
        if etype == 'callActivity' and el.get('calledElement'):
            node.set('calledElement', el['calledElement'])
        if etype in TASK_TYPES and el.get('implementation'):
            node.set('implementation', el['implementation'])
        if el.get('completionQuantity') is not None:
            node.set('completionQuantity', str(el['completionQuantity']))
        if el.get('startQuantity') is not None:
            node.set('startQuantity', str(el['startQuantity']))
        if el.get('isForCompensation') is not None:
            node.set('isForCompensation', str(el['isForCompensation']).lower())

        # Event definition sub-element
        evtd = el.get('eventDefinition')
        if evtd and evtd in EVT_DEFS:
            ed = ET.SubElement(node, b(EVT_DEFS[evtd]))
            ed.set('id', el['id'] + '_evtdef')
            if evtd == 'timer' and el.get('timerValue'):
                tt = el.get('timerType', 'duration')
                tag = {'cycle': 'timeCycle', 'date': 'timeDate'}.get(tt, 'timeDuration')
                tv = ET.SubElement(ed, b(tag))
                tv.text = el['timerValue']
            if evtd == 'message' and el.get('messageRef'):
                ed.set('messageRef', el['messageRef'])

        # Performer (resource assignment)
        if el.get('performer'):
            perf = ET.SubElement(node, b('performer'))
            rref = ET.SubElement(perf, b('resourceRef'))
            rref.text = el['performer']

        # Incoming/outgoing
        for fid in inc_map.get(el['id'], []):
            ie = ET.SubElement(node, b('incoming'))
            ie.text = fid
        for fid in out_map.get(el['id'], []):
            oe = ET.SubElement(node, b('outgoing'))
            oe.text = fid

        # Sub-process children
        if etype == 'subProcess' and el.get('children'):
            for ch in el['children']:
                ce = ET.SubElement(node, b(ch['type']))
                ce.set('id', ch['id'])
                if ch.get('name'):
                    ce.set('name', ch['name'])

    # Sequence flows
    for f in flows:
        sf = ET.SubElement(proc, b('sequenceFlow'))
        sf.set('id', f['id'])
        sf.set('sourceRef', f['source'])
        sf.set('targetRef', f['target'])
        if f.get('name'):
            sf.set('name', f['name'])
        if f.get('condition'):
            ce = ET.SubElement(sf, b('conditionExpression'))
            ce.set('{%s}type' % XSI, 'tFormalExpression')
            ce.text = f['condition']

    # Text annotations for extended attribute notes
    if ext_notes:
        for i, note in enumerate(ext_notes):
            ta = ET.SubElement(proc, b('textAnnotation'))
            ta.set('id', f'TextAnnotation_{i+1}')
            tx = ET.SubElement(ta, b('text'))
            tx.text = f'[Extended Attribute - Add in Bizagi] {note}'

    # === BPMN DI ===
    diagram = ET.SubElement(root, di_tag('BPMNDiagram'))
    diagram.set('id', 'BPMNDiagram_1')
    plane = ET.SubElement(diagram, di_tag('BPMNPlane'))
    plane.set('id', 'BPMNPlane_1')
    plane.set('bpmnElement', 'Collaboration_1')

    def add_bounds(parent, x, y, w, h):
        bd = ET.SubElement(parent, dc_tag('Bounds'))
        bd.set('x', str(int(x)))
        bd.set('y', str(int(y)))
        bd.set('width', str(int(w)))
        bd.set('height', str(int(h)))

    # Pool shape
    ps = ET.SubElement(plane, di_tag('BPMNShape'))
    ps.set('id', 'Participant_1_di')
    ps.set('bpmnElement', 'Participant_1')
    ps.set('isHorizontal', 'true')
    add_bounds(ps, POOL_X, POOL_Y, pool_w, pool_h)

    # Lane shapes
    for lane in lanes:
        li = lane_info[lane['id']]
        ls = ET.SubElement(plane, di_tag('BPMNShape'))
        ls.set('id', lane['id'] + '_di')
        ls.set('bpmnElement', lane['id'])
        ls.set('isHorizontal', 'true')
        add_bounds(ls, li['x'], li['y'], li['width'], li['height'])

    # Element shapes
    for el in elements:
        pos = positions.get(el['id'])
        if not pos:
            continue
        sh = ET.SubElement(plane, di_tag('BPMNShape'))
        sh.set('id', el['id'] + '_di')
        sh.set('bpmnElement', el['id'])
        if el['type'] in GW_TYPES:
            sh.set('isMarkerVisible', 'true')
        add_bounds(sh, pos['x'], pos['y'], pos['w'], pos['h'])

        if el.get('name'):
            lb = ET.SubElement(sh, di_tag('BPMNLabel'))
            lx = pos['x'] + pos['w'] / 2 - 40
            if el['type'] in EVENT_TYPES:
                ly = pos['y'] + pos['h'] + 5
            elif el['type'] in GW_TYPES:
                ly = pos['y'] - 20
            else:
                ly = pos['y'] + pos['h'] / 2 - 7
            add_bounds(lb, lx, ly, 80, 14)

    # Edge (sequence flow) DI
    for f in flows:
        sp = positions.get(f['source'])
        tp = positions.get(f['target'])
        if not sp or not tp:
            continue

        edge = ET.SubElement(plane, di_tag('BPMNEdge'))
        edge.set('id', f['id'] + '_di')
        edge.set('bpmnElement', f['id'])

        sx = sp['x'] + sp['w']
        sy = sp['y'] + sp['h'] / 2
        tx = tp['x']
        ty = tp['y'] + tp['h'] / 2

        # Determine if cross-lane flow
        src_el = next((e for e in elements if e['id'] == f['source']), None)
        tgt_el = next((e for e in elements if e['id'] == f['target']), None)
        same_lane = src_el and tgt_el and src_el.get('lane') == tgt_el.get('lane')

        if same_lane or abs(sy - ty) < 10:
            for wx, wy in [(sx, sy), (tx, ty)]:
                wp = ET.SubElement(edge, di_wp('waypoint'))
                wp.set('x', str(int(wx)))
                wp.set('y', str(int(wy)))
        else:
            mx = (sx + tx) / 2
            for wx, wy in [(sx, sy), (mx, sy), (mx, ty), (tx, ty)]:
                wp = ET.SubElement(edge, di_wp('waypoint'))
                wp.set('x', str(int(wx)))
                wp.set('y', str(int(wy)))

        if f.get('name'):
            lb = ET.SubElement(edge, di_tag('BPMNLabel'))
            add_bounds(lb, (sx + tx) / 2 - 20, min(sy, ty) - 15, 40, 14)

    # === BPSim 2.0 Simulation Data ===
    build_bpsim(root, defn)

    return root


def prettify(elem):
    rough = ET.tostring(elem, encoding='unicode', xml_declaration=False)
    # Add XML declaration manually
    rough = '<?xml version="1.0" encoding="UTF-8"?>\n' + rough
    try:
        parsed = minidom.parseString(rough)
        lines = parsed.toprettyxml(indent="  ").split('\n')
        # Remove minidom's xml declaration (we added our own) and blank lines
        result = []
        for line in lines:
            if line.strip().startswith('<?xml'):
                continue
            if line.strip():
                result.append(line)
        return '<?xml version="1.0" encoding="UTF-8"?>\n' + '\n'.join(result)
    except Exception:
        return rough


def main():
    parser = argparse.ArgumentParser(description='Generate BPMN 2.0 XML with BPSim 2.0 for Bizagi Modeler')
    parser.add_argument('--output', '-o', required=True, help='Output .bpmn file path')
    parser.add_argument('--definition', '-d', required=True, help='Process definition JSON file')
    args = parser.parse_args()

    with open(args.definition, 'r') as f:
        defn = json.load(f)

    root = build_xml(defn)
    xml_str = prettify(root)

    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(xml_str)

    print(f"BPMN file generated: {args.output}")
    print(f"   Process: {defn.get('processName', 'Unknown')}")
    print(f"   Lanes: {len(defn.get('lanes', []))}")
    print(f"   Elements: {len(defn.get('elements', []))}")
    print(f"   Flows: {len(defn.get('flows', []))}")

    resources = defn.get('resources', [])
    if resources:
        print(f"   Resources: {len(resources)}")
        for r in resources:
            print(f"     - {r['name']} ({r['id']})")

    sim = defn.get('simulation')
    if sim:
        scenarios = sim.get('scenarios', [])
        print(f"   Simulation Scenarios: {len(scenarios)}")
        for sc in scenarios:
            ep_count = len(sc.get('elementParameters', []))
            cal_count = len(sc.get('calendars', []))
            inherits = f" (inherits {sc['inherits']})" if sc.get('inherits') else ""
            print(f"     - {sc['name']}{inherits}: {ep_count} element params, {cal_count} calendars")

    if defn.get('extendedAttributeNotes'):
        print(f"\nExtended Attribute Reminders (add manually in Bizagi after import):")
        for note in defn['extendedAttributeNotes']:
            print(f"   - {note}")

    print(f"\nImport into Bizagi Modeler Desktop:")
    print(f"   1. Open Bizagi Modeler Desktop")
    print(f"   2. Export/Import tab > Import > BPMN")
    print(f"   3. Select: {args.output}")


if __name__ == '__main__':
    main()
