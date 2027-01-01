"""
Where the wing, the strut and the engines under the wing are drawn in the CPACS file (D70).
Written by the AeroTESS project; not DLR code.

The calculation takes wing.xRoot as the leading edge on the centre line of the aircraft: from there it finds the mean chord, the
centre of gravity and the tails. The shapes with a rectangle inside the fuselage start their sweep at the side of the fuselage, so
a wing drawn at xRoot stands too far forward. It is moved until the quarter point of its mean chord lies at wing.xMAC25.
Nothing here is read by the calculation.
"""
from math import cos, pi, tan

from aerotess.corrected.Lib.CPACS.Export.enums import WING_LOD


def meanQuarterPoint(stations):
    """x of the quarter point of the mean chord, from (y, x of the leading edge, chord), straight between the stations."""
    area = moment = 0.0
    for (y1, x1, c1), (y2, x2, c2) in zip(stations, stations[1:]):
        for t, weight in ((0.0, 1.0), (0.5, 4.0), (1.0, 1.0)):          # Simpson: exact, the products are of second degree
            c = c1 + t * (c2 - c1)
            area += weight * (y2 - y1) * c
            moment += weight * (y2 - y1) * c * (x1 + t * (x2 - x1) + 0.25 * c)
    return moment / area


def stations(wing):
    """(y, x of the leading edge from the root, chord) of the drawn wing, or None for a shape that needs no move."""
    from aerotess.corrected.Lib.CPACS.Export.Wing.Shape import advDoubletrapezoid, straightstrutbracedwing, strutbracedwing
    LoD = wing.LoD.getValue()
    if wing.aircraft.strut.active.getValue() and dict.get(wing.LoD, "status") != "fix":           # as wing.cpacsExport does, which comes later
        LoD = WING_LOD.SBW
    if LoD not in (WING_LOD.ADVDOUBLE, WING_LOD.SBW, WING_LOD.SBWStraight):
        return None
    span, Sref, yFus = wing.span.getValue(), wing.refArea.getValue(), wing.yFuselage.getValue()
    phiLE, dihedral = wing.phiLE.getValue() / 180.0 * pi, wing.dihedral.getValue() / 180.0 * pi
    taperRatio = wing.cTip.getValue() / wing.cRoot.getValue()
    if LoD == WING_LOD.ADVDOUBLE:
        eta = wing.etaKink.getValue()
        cRoot, cMiddle, cTip = advDoubletrapezoid.calcWing(span, Sref, taperRatio, wing.phiLE.getValue(), eta, wing.aircraft.fuselage.dfus.getValue())
    else:
        eta, etaFus = wing.aircraft.strut.etaStrut.getValue(), yFus / span * 2.0
        if LoD == WING_LOD.SBW:
            cRoot = strutbracedwing.calcWing(b=span, S=Sref, tau=taperRatio, eF=etaFus)
            cMiddle = cRoot + (wing.cTip.getValue() - cRoot) * (eta - etaFus) / (1 - etaFus)       # as drawn: with the tip chord of the calculation
        else:
            cRoot = cMiddle = straightstrutbracedwing.calcWing(b=span, S=Sref, tau=taperRatio, eF=etaFus, eS=eta)
        cTip = taperRatio * cRoot
    slope = tan(phiLE) / cos(dihedral)
    return [(0.0, 0.0, cRoot), (yFus, 0.0, cRoot), (eta * span / 2.0, (eta * span / 2.0 - yFus) * slope, cMiddle),
            (span / 2.0, (span / 2.0 - yFus) * slope, cTip)]


def shift(component):
    """How far behind its calculated place a component is drawn [m]: the wing, and with it the strut and the engines under the wing."""
    aircraft = component.aircraft
    if not (component is aircraft.wing or component is aircraft.strut or component is aircraft.engine and component.location.getValue() == 1.0):
        return 0.0
    try:
        where = stations(aircraft.wing)
        return 0.0 if where is None else aircraft.wing.xMAC25.getValue() - aircraft.wing.xRoot.getValue() - meanQuarterPoint(where)
    except ZeroDivisionError:                                              # no area or no root chord: this wing cannot be drawn; its export says so
        return 0.0
