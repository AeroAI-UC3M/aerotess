"""Run configuration, in the order of the original driver (aerotess/core/__init__.py AeroTESS.__init__ and
readCpacsConfig): configuration.json, then the fillDefaultConfig defaults for missing keys, then the toolSettings of
the input file.
"""
import ast
import importlib.util
import json
import math
import os

from . import xmlinput

TRUE_SET = ("True", "true", "1.0", "1.", "1")
FALSE_SET = ("False", "false", "0.0", "0.", "0")
# The keys that the runner or the core reads. Every other key of a configuration.json (paths of old installations, names of
# files that the original program wrote) has no effect; run_summary.json lists only these.
READ_KEYS = ("aircraftType", "createPlots", "debug", "deviationAmplitude", "extendedOutput", "includeStrut", "maxIterations",
             "resultOnErrorFile", "updateOnTheFly")


def check_config(config):
    """ValueError for a setting that the calculation cannot use (it names the setting), and the warnings for the others."""
    out = []
    n = config.get("maxIterations")
    if isinstance(n, bool) or not isinstance(n, (int, float)) or not n > 0 or not math.isfinite(n):
        raise ValueError("the setting maxIterations must be a positive finite number (it is %r)" % (n,))
    if isinstance(config.get("deviationAmplitude"), bool) or not isinstance(config.get("deviationAmplitude"), (int, float)):
        raise ValueError("the setting deviationAmplitude must be a number (it is %r)" % (config.get("deviationAmplitude"),))
    if config.get("debug"):
        raise ValueError("the setting debug is not supported: the original program then waits for a key after every iteration")
    for key in ("createPlots", "extendedOutput", "includeStrut", "updateOnTheFly"):
        if key in config and not isinstance(config[key], bool):
            out.append("setting %s: %r is not true or false; it counts as %s" % (key, config[key], "true" if config[key] else "false"))
    return out


def default_config(package="aerotess.core"):
    """The default configuration dict, read as a literal from AeroTESS.fillDefaultConfig (aerotess/core/__init__.py)
    of the package of an edition.

    fillDefaultConfig itself is not called: it uses dict.iteritems (Python 2 only; recorded, not transformed).
    The file is located without importing the package (its import would set up the core's logging)."""
    spec = importlib.util.find_spec(package)
    if spec is None or not spec.origin:
        raise RuntimeError("package %s not found" % package)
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


def read_config(root, config_path, package="aerotess.core"):
    """root: parsed input (xmlinput.parse). Returns (config, path of the configuration file used or None, warnings)."""
    config = {}
    notes = []
    used = None
    if config_path:
        with open(config_path, encoding="utf-8-sig") as f:      # a UTF-8 BOM (Windows Notepad) is accepted
            config = json.load(f)
        if not isinstance(config, dict):
            raise ValueError("%s: configuration must be a JSON object" % config_path)
        used = os.path.abspath(config_path)
    default = default_config(package)
    for k in sorted(set(config) - set(default) - set(READ_KEYS)):
        notes.append("setting %s of the configuration file: there is no such setting; it was not used%s" % (
            k[:60], ". The edition is chosen with the option --edition" if k == "edition" else ""))
    for k, v in default.items():
        if k not in config:
            config[k] = v
    settings = xmlinput.input_block(root) + "/toolSettings/"
    g = lambda name: xmlinput.get_text(root, settings + name)
    dev = g("deviationAmplitude")
    if dev is not None:
        try:
            config["deviationAmplitude"] = float(dev)
        except ValueError:
            raise ValueError("the setting deviationAmplitude of the input file is not a number: %r" % dev[:60])
    for key in ("extendedOutput", "calcSensitivities", "includeStrut"):
        v = g(key)
        if v in TRUE_SET:
            config[key] = True
        elif v in FALSE_SET:
            config[key] = False
        elif v:
            notes.append("setting %s of the input file: '%s' is not True or False; it was not used" % (key, v[:60]))
    nca = g("notConvergingAction")
    if nca in ("exit", "copyInput", "errorXML"):
        config["notConvergingAction"] = nca
    return config, used, check_config(config) + notes
