"""Toolspecific input reader: a pure-Python replacement for the TiXI-based importer of VAMPzero
(VAMPzero/Lib/GUI/gui.py importGUI). Ported from experimental/py3exp/harness/gui_reader.py (AT-0007).

The XML file is parsed with expat; DOCTYPE and ENTITY declarations are refused. The traversal and the
per-parameter actions re-state, without changes, the rules of gui.py:
  - components /cpacs/toolspecific/vampZero/components/component[i]; stop at the first missing component
    or empty/missing <name> (gui.py:54-62); disciplines[j] and parameters[k] until the first missing one
    (gui.py:65-90);
  - getText semantics of Lib/TIXI/tixi.py:147-160: None if the element is missing, else its text .strip();
  - setParameter (gui.py:115-164): component name mapping dict, else nameC.lower().strip('.').split('.');
    getParameter walks getattr with a capitalize() fallback and silently stays on the previous object when both
    fail (gui.py:98-113); then factor (setFactor(float)), value (setValueFix(float)), status (param['status'] =
    text) and exportTS, each in its own try/except that only records (bare except, as in gui.py).
Nothing is evaluated (no eval/exec of input text).
"""
import xml.parsers.expat


class UnsafeXML(Exception):
    pass


class Node(object):
    __slots__ = ("tag", "children", "text")

    def __init__(self, tag):
        self.tag = tag
        self.children = []
        self.text = []


def parse(path):
    with open(path, "rb") as f:
        data = f.read()
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise UnsafeXML("refused: DOCTYPE/ENTITY in %s" % path)
    p = xml.parsers.expat.ParserCreate()
    root = Node("#document")
    stack = [root]

    def refuse(*a):
        raise UnsafeXML("refused: DOCTYPE/ENTITY declaration")

    p.StartDoctypeDeclHandler = refuse
    p.EntityDeclHandler = refuse

    def start(tag, attrs):
        n = Node(tag)
        stack[-1].children.append(n)
        stack.append(n)

    def end(tag):
        stack.pop()

    def chars(s):
        stack[-1].text.append(s)

    p.StartElementHandler = start
    p.EndElementHandler = end
    p.CharacterDataHandler = chars
    p.Parse(data, True)
    return root


def find(root, xpath):
    """Resolve an absolute path of the form /a/b[2]/c (1-based indices, default 1) as tixiCheckElement does."""
    node = root
    for seg in xpath.strip("/").split("/"):
        if "[" in seg:
            tag, idx = seg[:-1].split("[")
            idx = int(idx)
        else:
            tag, idx = seg, 1
        hits = [c for c in node.children if c.tag == tag]
        if len(hits) < idx:
            return None
        node = hits[idx - 1]
    return node


def get_text(root, xpath):
    n = find(root, xpath)
    if n is None:
        return None
    return "".join(n.text).strip()


NAME_MAPPING = {'Htpairfoil': ['htp', 'htpairfoil'], 'Vtpairfoil': ['vtp', 'vtpairfoil'],
                'Wingairfoil': ['wing', 'wingairfoil'], 'Aircraft': [], 'Flap': ['wing', 'flap'],
                'Landinggear': ['landingGear'], 'LandingGear': ['landingGear'], '': []}   # gui.py:119-126


def get_parameter(aircraft, names):
    """gui.py:98-113."""
    param = aircraft
    trace = []
    for c in names:
        try:
            param = getattr(param, c)
            trace.append(c)
        except AttributeError:
            try:
                param = getattr(param, c.capitalize())
                trace.append(c.capitalize())
            except Exception:
                trace.append("(%s not found; stays)" % c)
    return param, trace


def set_parameter(aircraft, nameC, nameP, valueP, factorP, statusP, exportP):
    """gui.py:115-164 (log calls replaced by entries in the returned record)."""
    if nameC not in NAME_MAPPING:
        nameCList = nameC.lower().strip('.').split('.')
    else:
        nameCList = NAME_MAPPING[nameC]
    names = nameCList + [nameP]
    param, trace = get_parameter(aircraft, names)
    rec = {"component": nameC, "name": nameP, "value": valueP, "factor": factorP, "status": statusP,
           "exportTS": exportP, "path": ".".join(names), "resolved_trace": trace,
           "target": getattr(param, "longName", type(param).__name__), "actions": []}
    if factorP != '' and factorP is not None:
        try:
            param.setFactor(float(factorP))
            rec["actions"].append("setFactor(%r)" % float(factorP))
        except Exception as e:
            rec["actions"].append("factor failed: %s" % type(e).__name__)
    if valueP != '' and valueP is not None:
        try:
            param.setValueFix(float(valueP))
            rec["actions"].append("setValueFix(%r)" % float(valueP))
        except Exception as e:
            rec["actions"].append("value failed: %s" % type(e).__name__)
    if statusP != '' and statusP is not None:
        try:
            param['status'] = statusP
            rec["actions"].append("status=%r" % statusP)
        except Exception as e:
            rec["actions"].append("status failed: %s" % type(e).__name__)
    if exportP in ('true', 'True', '1.0', '1.', '1'):
        try:
            param['exportTS'] = True
            rec["actions"].append("exportTS=True")
        except Exception as e:
            rec["actions"].append("exportTS failed: %s" % type(e).__name__)
    try:
        rec["final_status"] = param['status']
        rec["final_value"] = param['value']
    except Exception:
        rec["final_status"] = rec["final_value"] = None
    return rec


def import_gui(aircraft, path):
    """gui.py:49-95 traversal. Returns the list of per-parameter records."""
    root = parse(path)
    top = "/cpacs/toolspecific/vampZero/components/"
    out = []
    countC = 1
    while True:
        pathC = top + 'component[' + str(countC) + ']'
        if find(root, pathC) is None:
            break
        nameC = get_text(root, pathC + '/name')
        if not nameC:
            break
        countD = 1
        while True:
            pathD = pathC + '/disciplines/discipline[' + str(countD) + ']'
            if find(root, pathD) is None:
                break
            countP = 1
            while True:
                pathP = pathD + '/parameters/parameter[' + str(countP) + ']'
                if find(root, pathP) is None:
                    break
                out.append(set_parameter(aircraft, nameC,
                                         get_text(root, pathP + '/name'), get_text(root, pathP + '/value'),
                                         get_text(root, pathP + '/factor'), get_text(root, pathP + '/status'),
                                         get_text(root, pathP + '/exportTS')))
                countP += 1
            countD += 1
        countC += 1
    return out
