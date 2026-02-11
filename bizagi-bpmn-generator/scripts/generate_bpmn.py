#!/usr/bin/env python3
"""
BPMN 2.0 XML Generator for Bizagi Modeler Desktop Import.
Generates .bpmn files with full DI layout for visual rendering.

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

# Register namespaces
ET.register_namespace('', BPMN)
ET.register_namespace('bpmndi', BPMNDI)
ET.register_namespace('dc', DC)
ET.register_namespace('di', DI)
ET.register_namespace('xsi', XSI)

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


def build_xml(defn):
    """Build the complete BPMN 2.0 XML."""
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
    root.set('exporterVersion', '1.0')

    # Collaboration
    collab = ET.SubElement(root, b('collaboration'))
    collab.set('id', 'Collaboration_1')
    part = ET.SubElement(collab, b('participant'))
    part.set('id', 'Participant_1')
    part.set('name', pname)
    part.set('processRef', pid)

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
        if etype == 'boundaryEvent' and el.get('attachedTo'):
            node.set('attachedToRef', el['attachedTo'])
            if el.get('cancelActivity') is not None:
                node.set('cancelActivity', str(el['cancelActivity']).lower())
        if etype == 'callActivity' and el.get('calledElement'):
            node.set('calledElement', el['calledElement'])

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
    parser = argparse.ArgumentParser(description='Generate BPMN 2.0 XML for Bizagi Modeler')
    parser.add_argument('--output', '-o', required=True, help='Output .bpmn file path')
    parser.add_argument('--definition', '-d', required=True, help='Process definition JSON file')
    args = parser.parse_args()

    with open(args.definition, 'r') as f:
        defn = json.load(f)

    root = build_xml(defn)
    xml_str = prettify(root)

    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(xml_str)

    print(f"✅ BPMN file generated: {args.output}")
    print(f"   Process: {defn.get('processName', 'Unknown')}")
    print(f"   Lanes: {len(defn.get('lanes', []))}")
    print(f"   Elements: {len(defn.get('elements', []))}")
    print(f"   Flows: {len(defn.get('flows', []))}")

    if defn.get('extendedAttributeNotes'):
        print(f"\n📝 Extended Attribute Reminders (add manually in Bizagi after import):")
        for note in defn['extendedAttributeNotes']:
            print(f"   • {note}")

    print(f"\n📥 Import into Bizagi Modeler Desktop:")
    print(f"   1. Open Bizagi Modeler Desktop")
    print(f"   2. Export/Import tab > Import > BPMN")
    print(f"   3. Select: {args.output}")


if __name__ == '__main__':
    main()
