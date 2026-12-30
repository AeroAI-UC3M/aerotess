"""Run configuration, in the order of the original driver (aerotess/core/__init__.py AeroTESS.__init__ and
readCpacsConfig): configuration.json, then the fillDefaultConfig defaults for missing keys, then the toolSettings of
the input file. Ported from experimental/py3exp/aerotess_legacy.py and harness/common.py (AT-0008).
"""
import ast
import importlib.util
import json
import os

from . import xmlinput

TRUE_SET = ("True", "true", "1.0", "1.", "1")
FALSE_SET = ("False", "false", "0.0", "0.", "0")
# The keys that the runner or the core reads. Every other key of a configuration.json (paths of old installations, names of
# files that the original program wrote) has no effect; run_summary.json lists only these (AT-0037).
READ_KEYS = ("aircraftType", "createPlots", "debug", "deviationAmplitude", "extendedOutput", "includeStrut", "maxIterations",
             "resultOnErrorFile", "updateOnTheFly")


def default_config():
    """The default configuration dict, read as a literal from AeroTESS.fillDefaultConfig (aerotess/core/__init__.py).

    fillDefaultConfig itself is not called: it uses dict.iteritems (Python 2 only; recorded, not transformed).
    The file is located without importing the package (its import would set up the core's logging)."""
    spec = importlib.util.find_spec("aerotess.core")
    if spec is None or not spec.origin:
        raise RuntimeError("package aerotess.core not found")
    with open(spec.origin, "rb") as f:
        tree = ast.parse(f.read())
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "fillDefaultConfig":
            for st in node.body:
                if isinstance(st, ast.Assign) and getattr(st.targets[0], "id", None) == "defaultConfig":
                    return ast.literal_eval(st.value)
    raise RuntimeError("fillDefaultConfig literal not found")


def default_config_path(input_path):
    """<input dir>/../configuration.json, as AeroTESS.__init__ reads <workingDir>/configuration.json with the input
    in <workingDir>/ToolInput/. None if absent."""
    cand = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(input_path))), "configuration.json")
    return cand if os.path.exists(cand) else None


def read_config(root, config_path):
    """root: parsed input (xmlinput.parse). Returns (config, path of the configuration file used or None)."""
    config = {}
    used = None
    if config_path:
        with open(config_path, encoding="utf-8-sig") as f:      # AT-0017: a UTF-8 BOM (Windows Notepad) is accepted
            config = json.load(f)
        if not isinstance(config, dict):
            raise ValueError("%s: configuration must be a JSON object" % config_path)
        used = os.path.abspath(config_path)
    for k, v in default_config().items():
        if k not in config:
            config[k] = v
    settings = xmlinput.input_block(root) + "/toolSettings/"
    g = lambda name: xmlinput.get_text(root, settings + name)
    dev = g("deviationAmplitude")
    if dev is not None:
        config["deviationAmplitude"] = float(dev)
    for key in ("extendedOutput", "calcSensitivities", "includeStrut"):
        v = g(key)
        if v in TRUE_SET:
            config[key] = True
        elif v in FALSE_SET:
            config[key] = False
    nca = g("notConvergingAction")
    if nca in ("exit", "copyInput", "errorXML"):
        config["notConvergingAction"] = nca
    return config, used
