"""Toolspecific input reader: a pure-Python replacement for the TiXI-based importer of the original program
(aerotess/core/Lib/GUI/gui.py importGUI). Ported from experimental/py3exp/harness/gui_reader.py (AT-0007).

The XML file is parsed with expat; DOCTYPE and ENTITY declarations are refused. The traversal and the
per-parameter actions re-state, without changes, the rules of gui.py:
  - components /cpacs/toolspecific/aerotess/components/component[i]; stop at the first missing component
    or empty/missing <name> (gui.py:54-62); disciplines[j] and parameters[k] until the first missing one
    (gui.py:65-90);
  - getText semantics of Lib/TIXI/tixi.py:147-160: None if the element is missing, else its text .strip();
  - setParameter (gui.py:115-164): component name mapping dict, else nameC.lower().strip('.').split('.');
    getParameter walks getattr with a capitalize() fallback and silently stays on the previous object when both
    fail (gui.py:98-113); then factor (setFactor(float)), value (setValueFix(float)), status (param['status'] =
    text) and exportTS, each in its own try/except that only records (bare except, as in gui.py).
Nothing is evaluated (no eval/exec of input text).
The block has the name of 0.2 or the one of 0.1 (AT-0037, DEC-0132): input_block().
"""
import xml.parsers.expat

BLOCK = "/cpacs/toolspecific/aerotess"
OLD_BLOCK = "/cpacs/toolspecific/vampZero"          # the name in input files of 0.1; still read


class UnsafeXML(Exception):
    pass


class TwoBlocks(Exception):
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


def input_block(root):
    """The path of the input block of this file: BLOCK, or OLD_BLOCK when the file has only that one. A file with both is
    refused (TwoBlocks): which one counts would be a guess."""
    names = [c.tag for cpacs in root.children if cpacs.tag == "cpacs" for t in cpacs.children if t.tag == "toolspecific"
             for c in t.children]
    new, old = BLOCK.split("/")[-1], OLD_BLOCK.split("/")[-1]
    if new in names and old in names:
        raise TwoBlocks("the input has two blocks, <%s> and <%s> (its name in version 0.1); keep one of them" % (new, old))
    return OLD_BLOCK if old in names else BLOCK


def old_block_note(root):
    """The line for a file with the block of 0.1, else None."""
    if input_block(root) != OLD_BLOCK:
        return None
    return "the input block <%s> has the name of version 0.1; it was read. Its new name is <%s>" % (
        OLD_BLOCK.split("/")[-1], BLOCK.split("/")[-1])


def _text(node, tag):
    """The text of the first child with this tag, "" without one."""
    for c in node.children:
        if c.tag == tag:
            return "".join(c.text).strip()
    return ""


def read_parameters(root):
    """The <parameter> nodes that import_gui reads, in its order (only for messages; import_gui itself does not use it)."""
    out, top = [], find(root, input_block(root) + "/components")
    for comp in [c for c in top.children if c.tag == "component"] if top is not None else []:
        if not _text(comp, "name"):
            break
        disciplines = find(comp, "disciplines")
        for d in [c for c in disciplines.children if c.tag == "discipline"] if disciplines is not None else []:
            parameters = find(d, "parameters")
            out += [c for c in parameters.children if c.tag == "parameter"] if parameters is not None else []
    return out


def lost_inputs(root):
    """What the reader does not reach, for the messages: (kind, [names]). kind "" : nothing is lost, "no block", "other block" (the
    name differs in capital letters only), "second toolspecific", "empty", or "lost" with one (component, name, unnamed) per input;
    unnamed: the program stopped at a component without a name before it."""
    path = input_block(root)
    tags = [c.tag for cpacs in root.children if cpacs.tag == "cpacs" for t in cpacs.children if t.tag == "toolspecific" for c in t.children]
    known = {p.split("/")[-1] for p in (BLOCK, OLD_BLOCK)}
    block = find(root, path)
    if block is None:
        if known & set(tags):
            return "second toolspecific", sorted(known & set(tags))
        other = [t for t in tags if t.lower() in {k.lower() for k in known}]
        return ("other block", other[:1]) if other else ("no block", [])
    read, lost = {id(p) for p in read_parameters(root)}, []

    def walk(node, component, unnamed):
        for c in node.children:
            name, stop = component, unnamed
            if c.tag == "component":
                name = _text(c, "name")
                unnamed = stop = unnamed or not name                       # it stops here: this component and all after it
            if id(c) not in read and (_text(c, "value") or _text(c, "factor")):
                lost.append((name, _text(c, "name"), stop))
            walk(c, name, stop)
    walk(block, "", False)
    return ("lost", lost) if lost else ("", []) if read else ("empty", [path.split("/")[-1]])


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
    top = input_block(root) + "/components/"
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
