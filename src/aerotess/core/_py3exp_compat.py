# AT-0007 (DEC-0017) generated helper; not DLR code. Python 2 builtins removed in Python 3.


def cmp(a, b):
    """Python 2 builtin cmp() for mutually ordered operands: -1, 0 or 1."""
    return (a > b) - (a < b)


# ---------------------------------------------------------------------------------------------------------------
# AT-0008 (DEC-0019) PY2-SEMANTICS-GLOBAL helpers; generated, not DLR code. Appended to aerotess/core/_py3exp_compat.py
# by make_tree.py (source: experimental/py3exp/helpers/py2sem.py). Each helper reproduces the CPython 2.7
# semantics of one operation under Python 3; the sources cited are CPython 2.7 (Objects/intobject.c,
# Objects/floatobject.c, Python/bltinmodule.c, Modules/mathmodule.c) and the Python 2.7 / NumPy 1.14
# documentation. The citations are from the published sources and were not re-fetched in AT-0008 (no network
# authorisation beyond git); the unit tests in tests/test_f1_helpers.py pin the documented literal examples.
# ---------------------------------------------------------------------------------------------------------------
import decimal as _decimal
import math as _math
import operator as _operator
import sys as _sys

# CPython 2.7 Python/bltinmodule.c builtin_round: NDIGITS_MAX = (int)((DBL_MANT_DIG - DBL_MIN_EXP) * 0.30103)
# and NDIGITS_MIN = -(int)((DBL_MAX_EXP + 1) * 0.30103) for IEEE 754 doubles (53, -1021, 1024).
_NDIGITS_MAX = int((53 - (-1021)) * 0.30103)        # 323
_NDIGITS_MIN = -int((1024 + 1) * 0.30103)           # -308
_ROUND_CTX = _decimal.Context(prec=1200, rounding=_decimal.ROUND_HALF_UP, Emax=_decimal.MAX_EMAX,
                              Emin=_decimal.MIN_EMIN, traps=[_decimal.InvalidOperation])


def _is_int(x):
    """Operand types for which Python 2 '/' is floor division.

    Python 2.7 Language Reference 5.6: "Plain or long integer division yields an integer of the same type; the
    result is that of mathematical division with the 'floor' function applied to the result" (int and long; bool
    is an int subclass, int_classic_div in Objects/intobject.c). NumPy 1.14 numpy.divide: "In Python 2, when both
    x1 and x2 are of an integer type, divide will behave like floor_divide" (integer scalars and integer arrays,
    dtype kinds 'i' and 'u').

    Not covered (left to Python 3 true division, recorded as unresolved): numpy bool scalars/arrays, for which the
    NumPy 1.14 divide loop selection on Python 2 is not established here; objects defining __div__.
    """
    if isinstance(x, int):
        return True
    np = _sys.modules.get("numpy")
    if np is not None:
        if isinstance(x, np.integer):
            return True
        if isinstance(x, np.ndarray) and x.dtype.kind in "iu":
            return True
    return False


def py2_div(a, b):
    """Python 2 classic division a / b (no `from __future__ import division`).

    Both operands integer-like (see _is_int): floor division, a // b. Python 3 `//` on int/bool is the same
    operation as Python 2 int_classic_div / long_classic_div (floor, ZeroDivisionError on zero), and NumPy
    floor_divide on integer types is the loop NumPy 1.14 used for divide on Python 2. Otherwise: a / b
    (Python 2 float_div / complex classic division / NumPy true_divide = Python 3 true division).
    """
    if _is_int(a) and _is_int(b):
        return a // b
    return a / b


def _py2_pow_raises(base, exp):
    """True exactly when CPython 2.7 float_pow raises ValueError and CPython 3 returns complex instead.

    Objects/floatobject.c float_pow (2.7): after the special cases for iw == 0, NaN and infinite operands and
    iv == 0, `if (iv < 0.0) { if (iw != floor(iw)) { PyErr_SetString(PyExc_ValueError, "negative number cannot be
    raised to a fractional power"); ...` (3.x: returns complex there). An int base with a float exponent reaches
    float_pow through int_pow -> NotImplemented. Only builtin int/float operand types are affected; float
    subclasses such as numpy.float64 use their own (identical in Python 2 and 3) nb_power.
    """
    return (type(base) in (int, float) and type(exp) is float and base < 0
            and not _math.isinf(base) and not _math.isinf(exp) and not _math.isnan(exp)
            and exp != _math.floor(exp))


def py2_pow(base, exp):
    """Python 2.7 base ** exp and two-argument pow(base, exp) (PyNumber_Power in both cases).

    Identical to the AT-0007 V1 helper (DEC-0018: faithful for every run-time type): ValueError where CPython 2.7
    float_pow raises it (see _py2_pow_raises), the Python 3 operator otherwise.
    """
    if _py2_pow_raises(base, exp):
        raise ValueError("negative number cannot be raised to a fractional power")
    return base ** exp


def _as_double(x):
    """CPython 2.7 PyFloat_AsDouble, as used by the "d" argument format of round() and by math.ceil/floor:
    a float (or float subclass) gives its value; other objects need nb_float (__float__), whose result must be a
    float; otherwise TypeError("a float is required")."""
    if isinstance(x, float):
        return float(x)
    f = getattr(type(x), "__float__", None)
    if f is None or isinstance(x, (str, bytes)):
        raise TypeError("a float is required")
    r = f(x)
    if not isinstance(r, float):
        raise TypeError("nb_float should return float object")
    return float(r)


def py2_round(number, ndigits=None):
    """Python 2.7 builtin round(number[, ndigits]).

    Python 2.7 Library Reference, round(): "Return the floating point value number rounded to ndigits digits after
    the decimal point. If ndigits is omitted, it defaults to zero. The result is a floating point number. Values
    are rounded to the closest multiple of 10 to the power minus ndigits; if two multiples are equally close,
    rounding is done away from 0 (so, for example, round(0.5) is 1.0 and round(-0.5) is -1.0)." and the note
    "round(2.675, 2) gives 2.67". Implementation (bltinmodule.c builtin_round, floatobject.c _Py_double_round):
    number via PyFloat_AsDouble; ndigits via PyNumber_AsSsize_t (index protocol); NaN, infinities and zeros are
    returned unchanged; ndigits > NDIGITS_MAX returns x, ndigits < NDIGITS_MIN returns 0.0 * x; otherwise the
    exact binary value is rounded to a decimal string (_Py_dg_dtoa, correctly rounded, with exact halfway cases
    corrected to round-half-away-from-zero) and converted back with _Py_dg_strtod; a result too large raises
    OverflowError("rounded value too large to represent").
    Here: Decimal(x) is the exact binary value, quantize(ROUND_HALF_UP) rounds it correctly with ties away from
    zero, float() of the decimal is correctly rounded like _Py_dg_strtod. Always returns a Python float.
    """
    x = _as_double(number)
    nd = 0 if ndigits is None else _operator.index(ndigits)
    if not _math.isfinite(x) or x == 0.0:
        return x
    if nd > _NDIGITS_MAX:
        return x
    if nd < _NDIGITS_MIN:
        return 0.0 * x
    q = _decimal.Decimal(x).quantize(_decimal.Decimal((0, (1,), -nd)), context=_ROUND_CTX)
    r = float(q)
    if _math.isinf(r):
        raise OverflowError("rounded value too large to represent")
    return r


def _py2_ceil_floor(x, f):
    xd = _as_double(x)
    if _math.isinf(xd) or _math.isnan(xd):
        return xd                       # C ceil/floor return the argument; math_1 sets no error for these inputs
    r = float(f(xd))                    # exact: the ceiling/floor of a finite double is a double
    return r if r != 0.0 else _math.copysign(0.0, xd)   # C ceil(-0.5) == -0.0, floor(-0.0) == -0.0


def py2_ceil(x):
    """Python 2.7 math.ceil(x): "Return the ceiling of x as a float" (Library Reference; mathmodule.c
    FUNC1(ceil, ceil, 0, ...) -> math_1: PyFloat_AsDouble, C ceil, float result; inf/nan returned unchanged)."""
    return _py2_ceil_floor(x, _math.ceil)


def py2_floor(x):
    """Python 2.7 math.floor(x): "Return the floor of x as a float" (as py2_ceil, with C floor)."""
    return _py2_ceil_floor(x, _math.floor)
# ---------------------------------------------------------------------------------------------------------------
# AT-0013 (DEC-0032) PY2-SEMANTICS-GLOBAL order helper; generated, not DLR code. Appended to aerotess/core/_py3exp_compat.py
# by make_tree.py for edition F1DO (source: experimental/py3exp/helpers/py2dict.py): CPython 2.7 dict iteration
# order for str keys. F1DO uses py2_dict_keys() where AeroTESS's control flow depends on the iteration order of an
# instance __dict__ (Handler/Component.py:253, component.converge). Pure functions, stdlib only, no state.
#
# Model of CPython 2.7.15 (Objects/stringobject.c string_hash, Objects/dictobject.c), reference platform
# Windows x64 / MSC v.1500 (LLP64: C `long` is 32 bits, `size_t` 64 bits), hash randomisation off
# (sys.flags.hash_randomization = 0, so _Py_HashSecret.prefix = suffix = 0):
#   string_hash: len 0 -> 0; x = p[0] << 7; for each byte c: x = (1000003 * x) ^ c  (wraps in C long);
#                x ^= len; x == -1 -> -2.
#   lookup / insert (lookdict_string, insertdict, insertdict_clean): i = (size_t)hash & mask; on collision
#                perturb = (size_t)hash (sign-extended from long), i = (i << 2) + i + perturb + 1 (mod 2**64),
#                slot i & mask, perturb >>= 5. A deleted key leaves a dummy slot; lookup returns the first
#                dummy seen when the key is absent (freeslot), and insertion reuses it.
#   size: PyDict_MINSIZE 8; after an insertion that added a key, resize when fill * 3 >= (mask + 1) * 2 to
#                the smallest power of two > (4 if used <= 50000 else 2) * used, re-inserting the active entries
#                in old slot order (dummies dropped). Deletion never resizes.
#   iteration:   slot order 0..mask, active entries only.
# ---------------------------------------------------------------------------------------------------------------

PY2DICT_VERSION = "1.0.0"
PERTURB_SHIFT = 5
MINSIZE = 8
_DUMMY = object()


def _wrap_signed(x, bits):
    m = 1 << bits
    x &= m - 1
    return x - m if x >= m >> 1 else x


def py2_str_hash(key, long_bits=32):
    """hash(str) of CPython 2.7 with hash randomisation off; `long_bits` = width of C long (32 on Windows x64)."""
    data = key.encode("latin-1") if isinstance(key, str) else bytes(key)
    if not data:
        return 0
    x = _wrap_signed(data[0] << 7, long_bits)
    for c in data:
        x = _wrap_signed(1000003 * x, long_bits) ^ c
    x = _wrap_signed(x ^ len(data), long_bits)
    return -2 if x == -1 else x


class Py2Dict(object):
    """Slot table of a CPython 2.7 dict with str keys (values are not modelled)."""

    def __init__(self, long_bits=32, size_t_bits=64, minused=0):
        self.long_bits = long_bits
        self.size_mod = 1 << size_t_bits
        self.table = [None] * MINSIZE          # None = never used; _DUMMY = deleted; else (hash, key)
        self.fill = 0
        self.used = 0
        if minused > 5:                        # _PyDict_NewPresized (BUILD_MAP n)
            self._resize(minused)

    @property
    def mask(self):
        return len(self.table) - 1

    def _probe(self, h):
        """Slot indices in probe order (lookdict_string / insertdict_clean)."""
        mask = self.mask
        i = (h % self.size_mod) & mask
        yield i
        perturb = h % self.size_mod
        while True:
            i = ((i << 2) + i + perturb + 1) % self.size_mod
            yield i & mask
            perturb >>= PERTURB_SHIFT

    def _lookup(self, key, h):
        freeslot = None
        for idx in self._probe(h):
            e = self.table[idx]
            if e is None:
                return idx if freeslot is None else freeslot, False
            if e is _DUMMY:
                if freeslot is None:
                    freeslot = idx
            elif e[0] == h and e[1] == key:
                return idx, True

    def _insert_clean(self, h, key):
        for idx in self._probe(h):
            if self.table[idx] is None:
                self.table[idx] = (h, key)
                return

    def _resize(self, minused):
        newsize = MINSIZE
        while newsize <= minused:
            newsize <<= 1
        old = self.table
        self.table = [None] * newsize
        self.fill = self.used
        for e in old:
            if e is not None and e is not _DUMMY:
                self._insert_clean(e[0], e[1])

    def insert(self, key):
        h = py2_str_hash(key, self.long_bits)
        idx, found = self._lookup(key, h)
        if found:
            return                              # value replaced in place; order unchanged
        if self.table[idx] is None:
            self.fill += 1
        self.table[idx] = (h, key)
        self.used += 1
        if self.fill * 3 >= (self.mask + 1) * 2:
            self._resize((2 if self.used > 50000 else 4) * self.used)

    def delete(self, key):
        h = py2_str_hash(key, self.long_bits)
        idx, found = self._lookup(key, h)
        if not found:
            raise KeyError(key)
        self.table[idx] = _DUMMY
        self.used -= 1

    def keys(self):
        return [e[1] for e in self.table if e is not None and e is not _DUMMY]


def py2_iter_order(insertion_sequence, deletions=(), long_bits=32, size_t_bits=64, presize=0):
    """Iteration order of a CPython 2.7 dict built by `insertion_sequence`.

    Items of `insertion_sequence` are keys (insert or update) or ("del", key) pairs; `deletions` is a shorthand for
    deletions applied after all insertions. `presize` = BUILD_MAP size hint of a dict display (0 = PyDict_New).
    """
    d = Py2Dict(long_bits, size_t_bits, presize)
    for item in insertion_sequence:
        if isinstance(item, tuple) and len(item) == 2 and item[0] == "del":
            d.delete(item[1])
        else:
            d.insert(item)
    for k in deletions:
        d.delete(k)
    return d.keys()


_CACHE = {}


def py2_dict_keys(d):
    """Keys of the Python 3 dict `d` in emulated CPython 2.7 (Windows x64) iteration order.

    Valid only for a dict built by insertions and value updates, without deletions: then Python 3 insertion order
    is the Python 2 insertion history (AT-0013 Stage 2 inventory). Returns a new list.
    """
    seq = tuple(d)
    r = _CACHE.get(seq)
    if r is None:
        r = py2_iter_order(seq)
        if len(_CACHE) < 4096:
            _CACHE[seq] = r
    return list(r)


# --- AT-0015 (DEC-0040), edition F1DOE: Python 2.7 text conversion of floats in the CPACS export layer ---
import re as _py2text_re


def py2_str(x):
    """CPython 2.7 str(x). For an exact float: float_str -> PyOS_double_to_string(x, 'g', 12, Py_DTSF_ADD_DOT_0),
    i.e. '%.12g' plus '.0' when the text has no '.', no exponent and is not inf/nan (Objects/floatobject.c,
    PyFloat_STR_PRECISION = 12). Every other type: str(x) unchanged (int/long, bool, str, None, numpy scalars:
    numpy >= 1.14 prints its scalars itself, identically under Python 2 and 3 [INF])."""
    if type(x) is float:
        s = "%.12g" % x
        if not any(c in s for c in ".en"):
            s += ".0"
        return s
    return str(x)


_PY2_SPEC = _py2text_re.compile(r"%(?:\(([^)]*)\))?([#0 +-]*)(\*|\d+)?(?:\.(\*|\d+))?[hlL]?([diouxXeEfFgGcrsa%])")


def py2_mod(fmt, args):
    """CPython 2.7 `fmt % args` for a str format. The only Python 2/3 difference on the export path is '%s' with an
    exact float argument (Python 2: str(float), 12 significant digits; Python 3: repr). Such arguments are
    replaced by py2_str(arg) before Python 3's own formatting; every other conversion and argument is passed
    unchanged, so errors (wrong argument count, bad specifier) are raised by the same operation."""
    if not isinstance(fmt, str):
        return fmt % args
    specs = [m.groups() for m in _PY2_SPEC.finditer(fmt) if m.group(5) != "%"]
    if isinstance(args, tuple):
        new, i = list(args), 0
        for key, flags, width, prec, conv in specs:
            if width == "*":
                i += 1
            if prec == "*":
                i += 1
            if conv == "s" and i < len(new) and type(new[i]) is float:
                new[i] = py2_str(new[i])
            i += 1
        return fmt % tuple(new)
    if specs and all(s[0] is not None for s in specs) and hasattr(args, "keys"):
        convs = {}
        for key, flags, width, prec, conv in specs:
            convs.setdefault(key, set()).add(conv)
        floats = [k for k, c in convs.items() if c == {"s"} and k in args and type(args[k]) is float]
        if floats:
            new = dict((k, args[k]) for k in convs if k in args)
            for k in floats:
                new[k] = py2_str(new[k])
            return fmt % new
        return fmt % args
    if type(args) is float and len(specs) == 1 and specs[0][4] == "s":
        return fmt % py2_str(args)
    return fmt % args


# --- AT-0015 (DEC-0040), edition F1DOE: linear interp1d as evaluated by SciPy 1.1.0 (the historical stack) ---
class py2_interp1d(object):
    """scipy.interpolate.interp1d(x, y) with the defaults the export layer uses (kind='linear', axis=-1, copy=True,
    bounds_error=None -> True, fill_value=nan, assume_sorted=False), evaluated with the arithmetic of SciPy 1.1.0
    (interpolate.py, interp1d.__init__ / _call_linear / _check_bounds; historical stack: SciPy 1.1.0, NumPy 1.14.3):
        x sorted by np.argsort (y taken in the same order);
        i = clip(searchsorted(x, x_new), 1, len(x) - 1); lo, hi = i - 1, i
        slope = (y[hi] - y[lo]) / (x[hi] - x[lo]); y_new = slope * (x_new - x[lo]) + y[lo]
    as separate numpy ufunc operations (no fused multiply-add). Current SciPy evaluates 1-D linear interpolation with
    numpy.interp, whose compiled loop may contract the multiply-add and differs in the last bit (AT-0015 Stage 2).
    Out-of-range x_new raises ValueError as SciPy 1.1.0 does. The result has the shape of x_new (0-d array for a
    scalar), as in SciPy."""

    def __init__(self, x, y):
        import numpy as np
        x = np.array(x, copy=True)
        y = np.array(y, copy=True)
        if x.ndim != 1:
            raise ValueError("the x array must have exactly one dimension.")
        if y.ndim == 0:
            raise ValueError("the y array must have at least one dimension.")
        if not np.issubdtype(y.dtype, np.inexact):
            y = y.astype(np.float64)
        ind = np.argsort(x, kind="quicksort")
        self.x = x[ind]
        self.y = np.take(y, ind, axis=-1)
        if self.x.shape[0] != self.y.shape[-1]:
            raise ValueError("x and y arrays must be equal in length along interpolation axis.")
        if len(self.x) < 2:
            raise ValueError("x and y arrays must have at least 2 entries")

    def __call__(self, x_new):
        import numpy as np
        x_new = np.asarray(x_new)
        shape = x_new.shape
        xs = x_new.ravel()
        if np.any(xs < self.x[0]):
            raise ValueError("A value in x_new is below the interpolation range.")
        if np.any(xs > self.x[-1]):
            raise ValueError("A value in x_new is above the interpolation range.")
        idx = np.searchsorted(self.x, xs).clip(1, len(self.x) - 1).astype(int)
        lo, hi = idx - 1, idx
        x_lo, x_hi = self.x[lo], self.x[hi]
        y_lo, y_hi = self.y[lo], self.y[hi]
        slope = (y_hi - y_lo) / (x_hi - x_lo)
        y_new = slope * (xs - x_lo) + y_lo
        return y_new.reshape(shape)
