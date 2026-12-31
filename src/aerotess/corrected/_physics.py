"""Corrections of the physics in the corrected edition of AeroTESS: functions that the changed lines of this package call.
Written by the AeroTESS project; not DLR code. The numbers in the docstrings are those of the table in MODIFICATIONS.md.

Functions that read parameters take the calling parameter as `self`: Parameter.getValue finds the caller through the
local variable `self` of the calling frame, so the dependencies between parameters stay complete."""
import math


# --- xRoot, D6: position of the wing and of the mean chords ------------------------------------------------------------------
CG_TARGET = 0.3                                                 # rearmost centre of gravity on the mean aerodynamic chord


def mean_chord_share(surface):
    """D6: the position of the mean aerodynamic chord is span / share * (1 + 2 l) / (1 + l). The span of the wing and of the
    tailplane is that of both sides, the span of the fin is its height, the span of the strut is the length of one strut."""
    return {'wing': 6., 'htp': 6., 'vtp': 3., 'strut': 3.}[surface.id]


# --- 1a, 1b, 1c: bounds while iterating; a run that ends on a bound is not converged ---------------------------------------
MASS_PER_PAYLOAD = 20.0
THRUST_TO_WEIGHT = 0.7
FUEL_PER_PAYLOAD = 10.0
FUELS = ("mFuelLOI", "mFuelALT", "mFuelCR", "mFuelCLIMB", "mFuelCLIMBAlternate", "mFuelRES", "mFuelTO", "mFuelDESCENT", "mFM")


def bounded_mass(self, value, payload):
    """1a: take-off mass at most 20 times the payload, only for a positive payload. `not <=` also catches nan."""
    hit = payload > 0. and not value <= MASS_PER_PAYLOAD * payload
    if hit:                                        # readable numbers, and which part of the mass it is
        self.corrected_bound = ("take-off mass bound: the calculated take-off mass (%.4g kg: empty mass %.4g kg, fuel %.4g kg, payload "
                        "%.4g kg) is larger than %g times the payload" % (value, dict.get(self.parent.oEM, "value"),
                                                                          dict.get(self.parent.fuel.mFM, "value"), payload, MASS_PER_PAYLOAD))
    else:
        self.corrected_bound = ("take-off mass bound: the calculated take-off mass (%s kg) is larger than %g times the payload "
                        "(%s kg)" % (value, MASS_PER_PAYLOAD, payload)) if hit else None
    return MASS_PER_PAYLOAD * payload if hit else value


def bounded_tw(self, value):
    """1b: thrust-to-weight ratio at most 0.7, only for a positive payload and only where this ratio sizes the engine
    (with a given sea-level thrust it feeds nothing, so there is nothing to bound)."""
    sizes = self.parent.engine.thrustTOISA.getStatus() != 'fix'
    hit = sizes and self.parent.payload.mPayload.getValue() > 0. and not value <= THRUST_TO_WEIGHT
    self.corrected_bound = ("thrust-to-weight bound: the sizing asks for a take-off thrust-to-weight ratio of %s, larger than "
                    "%g. A longer take-off field (aircraft.sTOFL), a larger wing (wing.refArea) or a given thrust "
                    "(engine.thrustTOISA) helps" % (value, THRUST_TO_WEIGHT)) if hit else None
    return THRUST_TO_WEIGHT if hit else value


def bounded_fuel(self, value):
    """1c: the fuel of a segment, and their sum, at most 10 times the payload, only for a positive payload. None (nothing was
    calculated in this sweep) passes. The payload-range runs start from the finished design and take payload out until the tanks
    are full; there the payload of the design counts, because the small rest says nothing about the size of the aircraft."""
    par = self.parent.aircraft.payload.mPayload
    payload = par.getValue()
    if payload > 0.:
        payload = max(payload, getattr(par, "corrected_design", 0.))
    hit = value is not None and payload > 0. and not value <= FUEL_PER_PAYLOAD * payload
    self.corrected_bound = ("fuel bound: the calculated %s (%.4g kg) is larger than %g times the payload (%.6g kg)"
                    % (self.longName, value, FUEL_PER_PAYLOAD, payload)) if hit else None
    return FUEL_PER_PAYLOAD * payload if hit else value


def bound_messages(aircraft):
    """The bounds on which the last sweep of this aircraft ended (empty: none)."""
    out = []
    pars = [getattr(aircraft, n, None) for n in ("mTOM", "twTO")]
    pars += [getattr(aircraft.fuel, n, None) for n in FUELS]
    for par in pars:
        text = getattr(par, "corrected_bound", None)
        if text and par.getStatus() != 'fix':
            out.append(text)
    return out


def quit_args(aircraft):
    """Handler/Aircraft.py calcAuto, more sweeps than maxIterations: the arguments of NotConvergingError."""
    msgs = bound_messages(aircraft)
    for m in msgs:
        aircraft.log.error("AeroTESS CALC: the run ends on the %s" % m)
    return ("; ".join(msgs),) if msgs else ()


def check_end(aircraft):
    """Handler/Aircraft.py calcAuto, after the convergence test: NotConvergingError if the run ends on a bound; the
    warnings on the range of validity (D42 and the changes of the second step), once per aircraft."""
    args = quit_args(aircraft)
    if args:
        from aerotess.corrected.Handler.Exceptions import NotConvergingError
        raise NotConvergingError(*args)
    if not hasattr(aircraft.payload.mPayload, 'corrected_design'):
        aircraft.payload.mPayload.corrected_design = dict.get(aircraft.payload.mPayload, "value")            # the first converged run is the design
    par = aircraft.fuel.mFuelTO
    if par.getStatus() != 'fix' and not getattr(par, "corrected_warned", False):
        par.corrected_warned = True
        for m in sfc_takeoff_range(dict.get(aircraft.engine.bypassRatio, "value"),
                                   dict.get(aircraft.engine.thrustTOISA, "value")):
            aircraft.log.warning("AeroTESS FUEL: %s" % m)
    if not getattr(aircraft.mTOM, "corrected_warned", False):
        aircraft.mTOM.corrected_warned = True
        for m in range_messages(aircraft):
            aircraft.log.warning("AeroTESS: %s" % m)


LONG_RANGE = 8.e6                                               # m


def range_messages(aircraft):
    """The lines about the range of validity of D55, D64, D65, D66, D67 and of the wing law (LWING), and the line about the
    cabin classes (LCLASS), for the values of a finished run. A quantity that
    is given in the input needs no line about the law that would calculate it."""
    def val(par):
        return dict.__getitem__(par, "value")

    def given(par):
        return par.getStatus() == 'fix'
    out, eng, fus, gear = [], aircraft.engine, aircraft.fuselage, aircraft.landingGear
    if not given(eng.mDotEngine) and (not given(eng.sfcCR)):
        t, b = val(eng.thrustTOISA) / 1000., val(eng.bypassRatio)
        if not 20. <= t <= 406. or not 1.0 <= b <= 8.4:
            out.append("air flow of the engine: %.1f kN of sea-level thrust and a bypass ratio of %.1f; the relation was made from "
                       "engines of 20 to 406 kN and 1.0 to 8.4" % (t, b))
    if not (given(gear.mLandingGear) and given(gear.mNoseGear)) and val(aircraft.mTOM) < 40000.0:
        out.append("mass of the landing gear: the law was made for jet transports above 40 t of take-off mass; this one has %.1f t"
                   % (val(aircraft.mTOM) / 1000.))
    if not given(aircraft.oIM):
        n = val(fus.nClasses)
        if n == 1:
            out.append("operator items: the law holds for a cabin with two classes; for this cabin with one class it takes %.3f "
                       "times the seats" % ONE_CLASS)
        elif n > 3:
            out.append("operator items: there is no law for %g classes; the law for three classes is used" % n)
    if given(fus.height) and given(fus.width) and given(fus.dfus):
        mean = (val(fus.height) + val(fus.width)) / 2.
        if abs(val(fus.dfus) / mean - 1.) > 0.01:
            out.append("fuselage: the given diameter (%.3f m) differs by more than 1 %% from the mean of height and width (%.3f m); "
                       "the given diameter is used" % (val(fus.dfus), mean))
    if given(aircraft.sTOFL) and (not given(eng.thrustTOISA)) and (val(aircraft.sTOFL) - FIELD_0 < FIELD_MIN):
        out.append("take-off: the field length (%.0f m) is below 1006 m, the shortest one of the relation; the thrust is that of "
                   "a field of 1006 m" % val(aircraft.sTOFL))
    line = wing_law_line(aircraft)
    if line:
        out.append(line)
    if not given(fus.nClasses) and val(aircraft.desRange) > LONG_RANGE:
        out.append("cabin: two cabin classes assumed, because fuselage.nClasses is not given; the design range is %.0f km"
                   % (val(aircraft.desRange) / 1000.))
    return out


# --- D1: true airspeed in climb and descent -----------------------------------------------------------------------------
def tas(ias, sigma):
    """D1: TAS = IAS/sqrt(sigma) (Raymer, 6th ed., p. 969); 0 while the density ratio is not known yet."""
    return ias / sigma ** 0.5 if sigma > 0. else 0.


def tas_top(self, ias, sigma):
    """D1: the same at the top of climb, not above the cruise speed TASCR; 0 while one of the two is not known yet."""
    cruise = self.parent.atmosphere.TASCR.getValue()
    return min(tas(ias, sigma), cruise) if cruise > 0. else 0.


# --- D17 residual: the factor in sweeps with update=False ----------------------------------------------------------------
def store_kept(self):
    """D17R: Parameter.update for a parameter whose calc returned nothing or raised in this sweep. calcValue then holds
    the present value, which already contains the factor: it is stored again without the factor (history and status as
    before)."""
    factor = dict.__getitem__(self, "factor")
    dict.__setitem__(self, "factor", 1.)
    try:
        return self.setValueCalc(dict.__getitem__(self, "calcValue"))
    finally:
        dict.__setitem__(self, "factor", factor)


# --- D51: leading-edge sweep of the fin ----------------------------------------------------------------------------------
def fin_phi_le(self):
    """D51: the two-sided formula of Wing/Geometry/phiLE.py with twice the aspect ratio of the fin (height^2/area)."""
    aspect = 2. * self.parent.aspectRatio.getValue()
    taper = self.parent.taperRatio.getValue()
    phi25 = self.parent.phi25.getValue()
    return math.degrees(math.atan(math.tan(math.radians(phi25)) + (1. - taper) / (aspect * (1. + taper))))


# --- D42: take-off specific fuel consumption ------------------------------------------------------------------------------
SFC_POINTS = ((1.1, 0.060), (1.65, 0.053), (2.5, 0.049), (3.5, 0.045), (4.5, 0.04525 - 0.00189 * 4.5))   # kg/(N h)


def sfc_takeoff(bpr):
    """D42: take-off SFC in kg/(N h) by bypass ratio (ICAO engine emissions databank, issue 27):
    0.04525 - 0.00189*BPR from 4.5; linear between the group means below; 0.060 below 1.1."""
    if bpr >= SFC_POINTS[-1][0]:
        return 0.04525 - 0.00189 * bpr
    if bpr <= SFC_POINTS[0][0]:
        return SFC_POINTS[0][1]
    for (x0, y0), (x1, y1) in zip(SFC_POINTS, SFC_POINTS[1:]):
        if bpr <= x1:
            return y0 + (y1 - y0) * (bpr - x0) / (x1 - x0)


def sfc_takeoff_range(bpr, thrust_isa):
    """D42: messages for an engine outside the range of the databank relation (per engine, sea level, ISA)."""
    out = []
    if thrust_isa < 80000.:
        out.append("take-off SFC: the sea-level thrust of one engine (%.1f kN) is below 80 kN; the relation is about 7 %% "
                   "low for such engines" % (thrust_isa / 1000.))
    if bpr > 12.7:
        out.append("take-off SFC: the bypass ratio (%.1f) is above 12.7, the largest one of the data" % bpr)
    return out


def sfc_takeoff_of(self):
    return sfc_takeoff(self.parent.aircraft.engine.bypassRatio.getValue())


# --- D41: drag of the extended landing gear --------------------------------------------------------------------------------
GEAR_K_TAKEOFF = 4.5e-5     # flaps in take-off position; 5.8e-5 without flaps, 3.16e-5 with full flaps


def gear_drag(mass, area):
    """D41: dCD = (W/S)*K*m^-0.215 with W/S in N/m2 and m in kg (Mair and Birdsall, as given by Sun et al. 2018, Eq. 7),
    m the take-off mass; 0 while the mass is not known yet."""
    return mass * 9.81 / area * GEAR_K_TAKEOFF * mass ** -0.215 if mass > 0. else 0.


# --- new inputs of the second step --------------------------------------------------------------------------------------------
def _input(component, name, value, unit, discipline, doc, calc=None):
    """A new parameter of a component. Its class has the name of the parameter, as everywhere in the program."""
    from aerotess.corrected.Handler.Parameter import parameter
    cls = type(name, (parameter,), {"__doc__": doc, "__module__": __name__, "calc": calc or (lambda self: None)})
    setattr(component, name, cls(value=value, unit=unit, doc=doc, status='init', parent=component, discipline=discipline))


def fuel_inputs(self):
    """D62"""
    _input(self, "fContingency", 0.05, '', 'Mass', "The contingency fuel as a fraction of the fuel of the flight, without reserves")


def fuselage_inputs(self):
    """D66. Without an input the section is a circle: both values show the diameter."""
    def calc(self):
        return self.parent.dfus.getValue()
    _input(self, "height", 0., 'm', 'Geometry', "The outer height of the fuselage section; give it together with the width", calc)
    _input(self, "width", 0., 'm', 'Geometry', "The outer width of the fuselage section; give it together with the height", calc)


def flap_inputs(self):
    """D13+D40"""
    _input(self, "deltaTO", 20., 'deg', 'Aerodynamic', "The flap angle at take-off. It changes the drag only; the lift is changed with dCLmaxTO")
    _input(self, "deltaL", 40., 'deg', 'Aerodynamic', "The flap angle at landing. It changes the drag only; the lift is changed with dCLmaxL")


class InputError(ValueError):
    """An input that cannot be used: the command line ends with exit status 2."""


def check_inputs(aircraft):
    """D66, before the calculation: height and width of the fuselage only together. If both are given and
    the diameter is not, the diameter is fixed with their mean. It has to be a given value, not a calculated one: nPaxR and
    nAisle take the seats abreast from the diameter only if it is given."""
    given = [n for n in ("height", "width") if getattr(aircraft.fuselage, n).getStatus() == 'fix']
    if len(given) == 1:
        raise InputError("fuselage.%s is given without fuselage.%s: give both or none of them"
                         % (given[0], {"height": "width", "width": "height"}[given[0]]))
    fus = aircraft.fuselage
    if len(given) == 2 and fus.dfus.getStatus() != 'fix':
        fus.dfus.setValueFix((fus.height.getValue() + fus.width.getValue()) / 2.)
        aircraft.log.info("AeroTESS: fuselage.dfus is given by the mean of height and width: %s m" % fus.dfus.getValue())


# --- BPR: the bypass ratio is a required input ---------------------------------------------------------------------------------
def check_bypass_ratio(aircraft):
    """BPR (D7), Handler/Aircraft.py inputs, before the calculation: without the value the program takes 4.0 or a
    relation with the engine diameter that does not hold (D7), without a line. A given diameter does not replace it."""
    if aircraft.engine.bypassRatio.getStatus() != 'fix':
        raise InputError("engine.bypassRatio is not given. Give the bypass ratio of the engine (parameter bypassRatio of the component "
                         "engine, for example 5.5; it stands in the data of the engine manufacturer)")
    if not aircraft.engine.bypassRatio.getValue() >= 0.:
        raise InputError("engine.bypassRatio is %s. Give a value that is not negative" % aircraft.engine.bypassRatio.getValue())


def check_new_inputs(aircraft):
    """Handler/Aircraft.py inputs, after the input is read: the checks of the new inputs, each one with its switch."""
    check_contingency(aircraft)
    check_inputs(aircraft)


def check_contingency(aircraft):
    """D62: fuel.fContingency is a fraction of the trip fuel. At -1 the law would divide by zero, and
    the program would go on without any reserve fuel and without a message."""
    par = aircraft.fuel.fContingency
    if par.getStatus() == 'fix' and not par.getValue() >= 0.:
        raise InputError("fuel.fContingency is %s. Give the contingency fuel as a fraction of the trip fuel, for example 0.05" % par.getValue())


# --- LWING: range of the wing mass law --------------------------------------------------------------------------------------------
WING_RANGE = (("wing loading", "kg/m2", 450., 750.), ("sweep", "deg", -40., 40.), ("aspect ratio", "", 6., 13.), ("taper ratio", "", 0.2, 0.6),
              ("thickness ratio", "", 0.10, 0.16))                                       # wing.mWing.calcDiss
STRUT_RANGE = (("aspect ratio", "", 12., 17.), ("thickness ratio", "", 0.10, 0.14), ("twist", "deg", -10., -4.), ("sweep", "deg", 10., 25.),
               ("take-off mass", "kg", 60000., 90000.), ("position of the strut", "", 0.5, 0.75), ("depth of the strut", "", 0.1, 0.2))   # calcStrut


def wing_law_line(aircraft):
    """LWING: the line about the wing mass law, None if every quantity is in its range or the mass of the wing is given. The taper ratio
    counts only if the user gave it: the one that the program computes itself, 0.448*0.963^sweep, is below the range for every
    sweep above 21.4 deg; a user who wants another one gives wing.taperRatio."""
    def val(par):
        return dict.__getitem__(par, "value")
    wing, strut = aircraft.wing, aircraft.strut
    if wing.mWing.getStatus() == 'fix':
        return None
    have = {"wing loading": val(aircraft.mTOM) / val(wing.refArea), "sweep": val(wing.phi25), "aspect ratio": val(wing.aspectRatio),
            "taper ratio": val(wing.taperRatio), "thickness ratio": val(wing.tcAVG), "twist": val(wing.twist), "take-off mass": val(aircraft.mTOM),
            "position of the strut": val(strut.etaStrut), "depth of the strut": val(strut.depth)}
    out = ["%s %s (%g to %g%s)" % (n, "%.0f" % have[n] if abs(have[n]) >= 1000. else "%.4g" % have[n], low, high, " " + unit if unit else "") for n, unit, low, high in
           (STRUT_RANGE if val(strut.active) else WING_RANGE) if not low <= have[n] <= high and (n != "taper ratio" or wing.taperRatio.getStatus() == 'fix')]
    return "mass of the wing: outside the range of the law: %s" % ", ".join(out) if out else None


# --- D55: air flow of the engine ----------------------------------------------------------------------------------------------
def engine_air_flow(self):
    """D55: the take-off air flow of one engine from its sea-level thrust and bypass ratio (a fit to data
    of 28 engines), corrected to cruise with total pressure and total temperature; 10 kg/s, the reset value of the program, while the
    thrust or the air is not known yet."""
    thrust = self.parent.thrustTOISA.getValue() / 1000.
    bpr = self.parent.bypassRatio.getValue()
    mach = self.parent.aircraft.machCR.getValue()
    temp = self.parent.aircraft.atmosphere.TCR.getValue()
    rho = self.parent.aircraft.atmosphere.rhoCR.getValue()
    if not (thrust > 0. and temp > 0. and rho > 0.):
        return 10.
    f = 1. + 0.2 * mach ** 2
    pressure = rho * 287.05 * temp
    return 2.316 * thrust ** 0.9159 * (1. + bpr) ** 0.4009 * pressure / 101325. * f ** 3.5 / math.sqrt(temp * f / 288.15)


# --- D61: fuel consumption in climb ---------------------------------------------------------------------------------------------
def sfc_climb(self):
    """D61: mean of the values at 1 500 ft and at cruise; between the two the consumption goes with (0.45 + 0.54*M)*sqrt(theta)
    (Mattingly, Eq. 3.54). 0.04, the constant of the program, while an input is not known yet."""
    air = self.parent.aircraft.atmosphere
    cruise = self.parent.sfcCR.getValue()
    ias = self.parent.aircraft.IASCLIMB.getValue()
    sigma, sound, t_low = air.sigmaFL15.getValue(), air.aFL15.getValue(), air.TFL15.getValue()
    mach, t_cr = air.MaCR.getValue(), air.TCR.getValue()
    if not (cruise > 0. and ias > 0. and sigma > 0. and sound > 0. and t_low > 0. and mach > 0. and t_cr > 0.):
        return 0.04

    def ratio(m, t):
        return (0.45 + 0.54 * m) * math.sqrt(t / 288.15)
    return cruise * (ratio(tas(ias, sigma) / sound, t_low) / ratio(mach, t_cr) + 1.) / 2.


# --- D62: contingency fuel --------------------------------------------------------------------------------------------------------
def with_contingency(self, reserve, holding, mission):
    """D62: the reserve fuel with the contingency fuel: a fraction f of the fuel of the flight, not less than 5 of the 30 minutes
    of holding. mission = flight + reserve + contingency, so the fraction of the flight is f/(1 + f) of mission - reserve."""
    f = self.parent.fContingency.getValue()
    return reserve + max(f / (1. + f) * (mission - reserve), holding / 6.)


# --- D64: mass of the landing gear ------------------------------------------------------------------------------------------------
NOSE_SHARE = 0.10


def gear_mass(self, share):
    """D64: a share of the mass of the complete landing gear, 1.8e-3*mLM**1.278 (LTH UL-442.0(T), calcLTH of this program)."""
    self.setDeviation(0.074)
    landing = self.parent.aircraft.mLM.getValue()
    return share * 1.8e-3 * landing ** 1.278 if landing > 0. else 0.


# --- D65: operator items ------------------------------------------------------------------------------------------------------------
ONE_CLASS = 0.845


def seats_two_classes(self, seats):
    """D65: the law needs the seats of a layout with two classes; 0.845 of those of a cabin with one class."""
    return ONE_CLASS * seats if self.parent.fuselage.nClasses.getValue() == 1 else seats


# --- D66: fuselage section ----------------------------------------------------------------------------------------------------------
def section_given(fuselage):
    return fuselage.height.getStatus() == 'fix' and fuselage.width.getStatus() == 'fix'


def section_factor(self):
    """D66: the third factor of the LTH law, max(height, width)/dfus; 1 if the section is not given."""
    if not section_given(self.parent):
        return 1
    return max(self.parent.height.getValue(), self.parent.width.getValue()) / self.parent.dfus.getValue()


# --- D67: take-off relation -----------------------------------------------------------------------------------------------------------
FIELD_0, FIELD_MIN = 228.6, 777.24     # m: 750 ft, and 3300 ft - 750 ft


def tw_field(loading, sigma, lift, field):
    """D67: T/W for a take-off field length (Takahashi 2025, Eq. 13: 750 ft + 31 ft per unit of the take-off parameter, not less
    than 3300 ft)."""
    return 1.935 * loading / (sigma * lift * max(field - FIELD_0, FIELD_MIN))


# --- D20: fin of a T-tail --------------------------------------------------------------------------------------------------------------
def fin_mass_t_tail(self):
    """D20: the law of the conventional fin times 1 + 0.15*Sh/Sv (Torenbeek 1982, p. 282, tail at the tip of the fin); 0 while the
    area is not known yet."""
    self.setDeviation(0.12)
    fin = self.parent.refArea.getValue()
    tail = self.parent.aircraft.htp.refArea.getValue()
    return 25.056 * fin ** 1.0033 * (1. + 0.15 * tail / fin) if fin > 0. else 0.


# --- D56: balanced field length --------------------------------------------------------------------------------------------------------
GROUND_LIFT = 0.7


def balanced_field(mass, thrust, engines, q_area, v_stall, v_liftoff, v2, lift, drag, drag_oei, oswald, aspect):
    """D56: the field length with an engine failure at V1. The equations of motion are those of sTOFL.calc; new are the search for V1
    (bisection between half the stall speed and the lift-off speed), the lift coefficient 0.7 until lift-off, where the ground run
    ends, and the case without a balance: the longer of the two distances. The climb to 35 ft is flown at V2; the distance for the
    acceleration from lift-off to V2 is not counted. thrust: all engines at rest; q_area: dynamic pressure times wing area over V**2;
    lift: maximum lift coefficient at take-off; drag: coefficient without lift, with the gear and the flaps out."""
    v_liftoff, v2 = v_liftoff.real, v2.real                     # cmath gives complex numbers
    g, mu, left = 9.81, 0.03, (engines - 1.) / engines
    lift2 = lift * (v_stall / v2) ** 2
    ground = drag + GROUND_LIFT ** 2 / (math.pi * oswald * aspect)
    climb = drag + lift2 ** 2 / (math.pi * oswald * aspect) + drag_oei

    def acceleration(v, part, cl, cd):
        return (thrust * (1. - v * 0.0015) * part - mu * (mass * g - cl * q_area * v ** 2) - cd * q_area * v ** 2) / mass
    a0, a2 = thrust / mass - mu * g, acceleration(v_liftoff, left, GROUND_LIFT, ground + drag_oei)
    gradient = thrust * (1. - v2 * 0.0015) * left / (mass * g) - climb / lift2

    def failed(v1):
        return acceleration(v1, left, GROUND_LIFT, ground + drag_oei)

    def stop(v1):                                               # 4 s until the brakes work, then 0.35 g
        return 4. * v1 + 8. * failed(v1) + (v1 + 4. * failed(v1)) ** 2 / (2. * 0.35 * g)

    def go(v1):                                                 # to lift-off and to 35 ft with one engine less
        mean = 0.3 * failed(v1) + 0.7 * a2
        return (v_liftoff ** 2 - v1 ** 2) / (2. * mean) + 0.3048 * 35. / gradient if mean > 0. and gradient > 0. else float("inf")
    low, high = 0.5 * v_stall, v_liftoff
    if stop(low) >= go(low):
        v1 = low
    elif stop(high) <= go(high):
        v1 = high
    else:
        for _ in range(60):
            v1 = (low + high) / 2.
            if stop(v1) < go(v1):
                low = v1
            else:
                high = v1
    after = max(stop(v1), go(v1)) if go(v1) < float("inf") else stop(v1)
    return v1 ** 2 / (2. * (0.3 * a0 + 0.7 * acceleration(v1, 1., GROUND_LIFT, ground))) + after


# --- D13, D40: drag of the flaps --------------------------------------------------------------------------------------------------------
def flap_drag(self, angle):
    """D13+D40: 0.0074*(flap area/wing area)*(angle - 10 deg), slotted flaps (Raymer, 6th ed., Eq. 12.61). flap.refArea is the flap
    itself on one side of the wing: chord ratio times flapped wing area. No drag below 10 deg."""
    return 0.0074 * 2. * self.parent.refArea.getValue() / self.parent.wing.refArea.getValue() * max(angle - 10., 0.)
