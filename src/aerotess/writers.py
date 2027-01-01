"""Output writers. Formats as the original program wrote them on the historical Windows host.
"""
import collections
import csv


def py2_str_float(x):
    """Python 2.7 str(float): '%.12g' plus '.0' when the result has no '.', 'e', 'n' (inf/nan).

    CPython 2.7 float_str -> PyOS_double_to_string(x, 'g', 12, Py_DTSF_ADD_DOT_0)."""
    s = "%.12g" % x
    if not any(c in s for c in ".en"):
        s += ".0"
    return s


def py2_str(v):
    if type(v) is float:
        return py2_str_float(v)
    return str(v)


def write_m(aircraft, path):
    """aerotess.m / ResultOnError.m in resultExport order (component.getParameters(True),
    Lib/CPACS/Export/export.py:89) and Parameter.resultExport line layout, with Python 2 str(float).
    Returns (number of lines, value-type anomalies)."""
    anomalies = []
    lines = []
    for para in aircraft.getParameters(True):
        if not hasattr(para, "resultExport"):
            continue
        v = dict.__getitem__(para, "value")
        if issubclass(type(v), complex):
            v = v.real
        if type(v) == str:
            lines.append(str(para.longName + "='" + str(v) + "';\n"))
        else:
            if type(v) not in (float, int):
                anomalies.append({"param": para.longName, "type": type(v).__name__, "repr": repr(v)[:80]})
            lines.append(str(para.longName + "=" + py2_str(v) + ";\n"))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(lines)
    return len(lines), anomalies


def add_edition(path, name):
    """The last line of the results file of an edition other than `legacy`. The file of `legacy` has no such line: it is, byte by byte, the
    file of the versions before 0.3. The line ends as the others of the file: the export layer writes the line ends of the computer."""
    with open(path, "rb+") as f:
        end = b"\r\n" if f.read().endswith(b"\r\n") else b"\n"
        f.write(("tool.edition='%s';" % name).encode("utf-8") + end)


def count_lines(path):
    with open(path, "rb") as f:
        return f.read().count(b"\n")


def write_statuses(aircraft, path):
    """statuses.csv: longName, occurrence, status of every exported parameter (resultExport order)."""
    seen = collections.Counter()
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["longName", "occurrence", "status"])
        for p in aircraft.getParameters(True):
            if not hasattr(p, "resultExport"):
                continue
            seen[p.longName] += 1
            w.writerow([p.longName, seen[p.longName], dict.__getitem__(p, "status")])


def write_prpoints(data, path):
    """Lib/Matplotlib/Plots/plotPayloadRange.py:91-98, verbatim format; CRLF line ends as written on the historical
    Windows host (text mode 'w')."""
    points = zip(data['range'], data['payload'])
    with open(path, "w", newline="\r\n", encoding="ascii") as outfile:
        cases = []
        outfile.write('Range0;Payload0;RangeA;PayloadA;RangeB;PayloadB;RangeC;PayloadC\n')
        for p in points:
            cases.append("%f;%f" % (p))
        outfile.write(';'.join(cases) + '\n')


def iteration_runs(log_path):
    """Checked-sweep 'Iteration' lines per calcAuto run, from the debug log of the core."""
    runs, cur = [], None
    with open(log_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.rstrip().endswith("AeroTESS CALCAuto"):
                cur = 0
            elif "AeroTESS CALC: Iteration" in line and cur is not None:
                cur += 1
            elif "AeroTESS CALCAuto: done." in line and cur is not None:
                runs.append(cur)
                cur = None
    if cur is not None:
        runs.append(cur)
    return runs
