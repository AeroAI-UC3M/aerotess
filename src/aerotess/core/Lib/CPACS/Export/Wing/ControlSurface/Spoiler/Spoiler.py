"""
Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.

Copyright: Deutsches Zentrum fuer Luft- und Raumfahrt e.V., 2015 (c)
Contact: daniel.boehnke@dlr.de and jonas.jepsen@dlr.de
"""
# Modified by the AeroTESS project (UC3M) for Python 3: see src/aerotess/core/MODIFICATIONS.md
from aerotess.core._py3exp_compat import py2_str, py2_mod
from aerotess.core._py3exp_compat import py2_div, py2_pow, py2_ceil
from aerotess.core.Lib.CPACS.Export.Wing.ControlSurface.Flap.Flap import calcChordLengthAtEta
from aerotess.core.Lib.CPACS.Export.export import getObjfromXpath
from aerotess.core.Lib.CPACS.cpacs import controlSurfaceBorderSpoilerType, leadingEdgeShapeType, doubleBaseType, controlSurfacesType, controlSurfaceOuterShapeSpoilerType, stringBaseType, leadingEdgeDevicesType, leadingEdgeDeviceType, stringUIDBaseType, spoilersType, wingComponentSegmentStructureType, spoilerType
from math import pi, ceil, tan, atan, sin, cos
from types import NoneType
from aerotess.core._py3exp_compat import py2_interp1d
from aerotess.core.Lib.Log.log import zeroLogger
from aerotess.core.Lib.CPACS.Export.Wing.Structure.functions import createShell, createSpars, createRibs
rad = py2_div(pi, 180.0)
log = zeroLogger('Spoiler')

def createSpoilers(parentWingCPACS, parentWingAeroTESS, mySpoiler):
    """
    This is the main export method for the wing's spoilers
    
    * It assumes a constant absolut chord for all spoilers
    * Spoiler start outboard and move inboard close behind the rearspar
    * They are rectangular
    
    """
    cpacsPath = '/cpacs/vehicles/aircraft/model/wings/wing[' + parentWingAeroTESS.id + ']'
    cpacsWing = getObjfromXpath(parentWingCPACS, cpacsPath)
    cpacsComponentSegment = cpacsWing.get_componentSegments().get_componentSegment()[0]
    mySpoilers = []
    span = py2_div(parentWingAeroTESS.span.getValue(), 2.0)
    etaKink = parentWingAeroTESS.etaKink.getValue()
    yFus = parentWingAeroTESS.yFuselage.getValue()
    etaFus = py2_div(yFus, span)
    spoilerArea = mySpoiler.refArea.getValue()
    spoilerChord = mySpoiler.chord.getValue()
    spoilerOuterEta = mySpoiler.outerEta.getValue()
    sparOffset = 0.02
    xsiSparRoot = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[3].get_xsi().valueOf_)
    xsiSparFuselage = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[4].get_xsi().valueOf_)
    xsiSparKink = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[5].get_xsi().valueOf_)
    xsiSparTip = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[6].get_xsi().valueOf_)
    etaSparRoot = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[3].get_eta().valueOf_)
    etaSparFuselage = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[4].get_eta().valueOf_)
    etaSparKink = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[5].get_eta().valueOf_)
    etaSparTip = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[6].get_eta().valueOf_)
    xsiSpar_interp = py2_interp1d([etaSparRoot, etaSparFuselage, etaSparKink, etaSparTip], [xsiSparRoot, xsiSparFuselage, xsiSparKink, xsiSparTip])
    outerSpan = (spoilerOuterEta - etaKink) * span
    outerArea = spoilerChord * outerSpan
    nOuterSpoiler = py2_div(py2_pow(outerSpan, 2), outerArea * 2.0)
    log.debug(py2_mod('AeroTESS SPOILER: Exporting %s Spoiler outside of the kink for an area of %s m2.', (py2_str(nOuterSpoiler), py2_str(outerArea))))
    if nOuterSpoiler <= 1.0:
        outerEtaLE = spoilerOuterEta
        innerEtaLE = spoilerOuterEta - py2_div(outerSpan, span)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
        innerXsiLE = xsiSpar_interp(innerEtaLE) + sparOffset
        spoilerPhi = calcPhiLESpoiler(outerEtaLE, innerEtaLE, outerXsiLE, innerXsiLE, parentWingAeroTESS, cpacsWing)
        deltaEta = sin(spoilerPhi) * spoilerChord
        deltaXsi = cos(spoilerPhi) * spoilerChord
        outerEtaTE = outerEtaLE - py2_div(deltaEta, span)
        outerXsiTE = outerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerEtaTE = innerEtaLE - py2_div(deltaEta, span)
        innerXsiTE = innerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        if innerEtaTE < etaKink:
            innerEtaTE = etaKink
            innerXsiTE = innerXsiLE + py2_div(spoilerChord, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        mySpoilers.append(createSpoiler('OuterSpoiler1', parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
    elif nOuterSpoiler > 1.0 and nOuterSpoiler <= 2.0:
        outerEtaLE = spoilerOuterEta
        innerEtaLE = spoilerOuterEta - py2_div(py2_div(outerSpan, span), 2.0)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
        innerXsiLE = xsiSpar_interp(innerEtaLE) + sparOffset
        spoilerPhi = calcPhiLESpoiler(outerEtaLE, innerEtaLE, outerXsiLE, innerXsiLE, parentWingAeroTESS, cpacsWing)
        deltaEta = sin(spoilerPhi) * spoilerChord
        deltaXsi = cos(spoilerPhi) * spoilerChord
        outerEtaTE = outerEtaLE - py2_div(deltaEta, span)
        outerXsiTE = outerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerEtaTE = innerEtaLE - py2_div(deltaEta, span)
        innerXsiTE = innerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        mySpoilers.append(createSpoiler('OuterSpoiler2', parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
        outerEtaLE = innerEtaLE
        innerEtaLE = spoilerOuterEta - py2_div(outerSpan, span)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
        innerXsiLE = xsiSpar_interp(innerEtaLE) + sparOffset
        spoilerPhi = calcPhiLESpoiler(outerEtaLE, innerEtaLE, outerXsiLE, innerXsiLE, parentWingAeroTESS, cpacsWing)
        deltaEta = sin(spoilerPhi) * spoilerChord
        deltaXsi = cos(spoilerPhi) * spoilerChord
        outerEtaTE = outerEtaLE - py2_div(deltaEta, span)
        outerXsiTE = outerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerEtaTE = innerEtaLE - py2_div(deltaEta, span)
        innerXsiTE = innerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        if innerEtaTE < etaKink:
            innerEtaTE = etaKink
            innerXsiTE = innerXsiLE + py2_div(spoilerChord, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        mySpoilers.append(createSpoiler('OuterSpoiler1', parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
    elif nOuterSpoiler > 2.0:
        n = int(py2_ceil(nOuterSpoiler))
        outerEtaLE = spoilerOuterEta
        innerEtaLE = outerEtaLE - py2_div(py2_div(outerSpan, span), n)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
        innerXsiLE = xsiSpar_interp(innerEtaLE) + sparOffset
        spoilerPhi = calcPhiLESpoiler(outerEtaLE, innerEtaLE, outerXsiLE, innerXsiLE, parentWingAeroTESS, cpacsWing)
        deltaEta = sin(spoilerPhi) * spoilerChord
        deltaXsi = cos(spoilerPhi) * spoilerChord
        outerEtaTE = outerEtaLE - py2_div(deltaEta, span)
        outerXsiTE = outerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerEtaTE = innerEtaLE - py2_div(deltaEta, span)
        innerXsiTE = innerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        mySpoilers.append(createSpoiler('OuterSpoiler' + py2_str(n), parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
        for i in range(2, n):
            outerEtaLE = innerEtaLE
            innerEtaLE = outerEtaLE - py2_div(py2_div(outerSpan, span), n)
            outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
            innerXsiLE = xsiSpar_interp(innerEtaLE) + sparOffset
            spoilerPhi = calcPhiLESpoiler(outerEtaLE, innerEtaLE, outerXsiLE, innerXsiLE, parentWingAeroTESS, cpacsWing)
            deltaEta = sin(spoilerPhi) * spoilerChord
            deltaXsi = cos(spoilerPhi) * spoilerChord
            outerEtaTE = outerEtaLE - py2_div(deltaEta, span)
            outerXsiTE = outerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
            innerEtaTE = innerEtaLE - py2_div(deltaEta, span)
            innerXsiTE = innerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
            mySpoilers.append(createSpoiler('OuterSpoiler' + py2_str(n - i + 1), parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
        outerEtaLE = innerEtaLE
        innerEtaLE = spoilerOuterEta - py2_div(outerSpan, span)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
        innerXsiLE = xsiSpar_interp(innerEtaLE) + sparOffset
        spoilerPhi = calcPhiLESpoiler(outerEtaLE, innerEtaLE, outerXsiLE, innerXsiLE, parentWingAeroTESS, cpacsWing)
        deltaEta = sin(spoilerPhi) * spoilerChord
        deltaXsi = cos(spoilerPhi) * spoilerChord
        outerEtaTE = outerEtaLE - py2_div(deltaEta, span)
        outerXsiTE = outerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerEtaTE = innerEtaLE - py2_div(deltaEta, span)
        innerXsiTE = innerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        if innerEtaTE < etaKink:
            innerEtaTE = etaKink
            innerXsiTE = innerXsiLE + py2_div(spoilerChord, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        mySpoilers.append(createSpoiler('OuterSpoiler1', parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
    deltaArea = spoilerArea - outerArea
    noExport = False
    if deltaArea <= 0.0:
        log.warning(py2_mod('AeroTESS SPOILER: Outboard Spoiler area already exceeds the required spoiler area by: %s', py2_str(deltaArea)))
        noExport = True
    calcArea = 0.0
    maxInnerArea = (etaKink - etaFus) * span * spoilerChord
    if maxInnerArea >= deltaArea and noExport == False:
        innerSpan = 0.0
        while True:
            innerSpan += 0.01
            oldArea = calcArea
            calcArea = innerSpan * spoilerChord
            if abs(deltaArea - calcArea) < 0.1:
                break
            if innerSpan > (etaKink - etaFus) * span:
                log.warning(py2_mod('AeroTESS SPOILER: The spoiler span of the inner spoiler exceeds the available span betweent fuselage and kink, continuing with calcArea = %s', py2_str(calcArea)))
                break
            if oldArea > calcArea:
                log.warning(py2_mod('AeroTESS SPOILER: Inner spoiler area apparently reached a maximum, continuing with calcArea = %s', py2_str(calcArea)))
                break
    elif noExport == False:
        log.warning('AeroTESS SPOILER: There is not sufficient space for the inner spoiler(s) between the kink and the fuselage!')
        spoilerChord = py2_div(deltaArea, (etaKink - etaFus) * span)
        innerSpan = (etaKink - etaFus) * span
        calcArea = deltaArea
        log.warning(py2_mod('AeroTESS SPOILER: The spoilerchord will be enlarged to %s!', py2_str(spoilerChord)))
    if noExport == True:
        nInnerSpoiler = 0
        log.debug(py2_mod('AeroTESS SPOILER: Exporting %s Spoiler inside of the kink.', py2_str(nInnerSpoiler)))
    else:
        nInnerSpoiler = py2_div(py2_pow(innerSpan, 2), calcArea * 3.0)
        log.debug(py2_mod('AeroTESS SPOILER: Exporting %s Spoiler inside of the kink for an area of %s m2.', (py2_str(nInnerSpoiler), py2_str(calcArea))))
    if nInnerSpoiler == 0:
        pass
    elif nInnerSpoiler <= 1:
        outerEtaLE = etaKink
        innerEtaLE = outerEtaLE - py2_div(innerSpan, span)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
        chordInnerSpoiler = (1 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing)
        innerXsiLE = 1 - py2_div(chordInnerSpoiler, calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing))
        outerEtaTE = outerEtaLE
        outerXsiTE = outerXsiLE + py2_div(spoilerChord, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerEtaTE = innerEtaLE
        innerXsiTE = innerXsiLE + py2_div(spoilerChord, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        mySpoilers.append(createSpoiler('InnerSpoiler1', parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
    elif nInnerSpoiler > 1.0 and nInnerSpoiler <= 2.0:
        outerEtaLE = etaKink
        innerEtaLE = outerEtaLE - py2_div(py2_div(innerSpan, span), 2.0)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
        chordInnerSpoiler = (1 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing)
        innerXsiLE = 1 - py2_div(chordInnerSpoiler, calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing))
        outerEtaTE = outerEtaLE
        outerXsiTE = outerXsiLE + py2_div(spoilerChord, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerEtaTE = innerEtaLE
        innerXsiTE = innerXsiLE + py2_div(spoilerChord, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        mySpoilers.append(createSpoiler('InnerSpoiler2', parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
        outerEtaLE = innerEtaLE
        innerEtaLE = outerEtaLE - py2_div(py2_div(innerSpan, span), 2.0)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
        chordInnerSpoiler = (1 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing)
        innerXsiLE = 1 - py2_div(chordInnerSpoiler, calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing))
        outerEtaTE = outerEtaLE
        outerXsiTE = outerXsiLE + py2_div(spoilerChord, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerEtaTE = innerEtaLE
        innerXsiTE = innerXsiLE + py2_div(spoilerChord, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        mySpoilers.append(createSpoiler('InnerSpoiler1', parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
    if type(cpacsComponentSegment.get_controlSurfaces()) == NoneType:
        cpacsComponentSegment.set_controlSurfaces(controlSurfacesType())
    if type(cpacsComponentSegment.get_controlSurfaces().get_spoilers()) == NoneType:
        cpacsComponentSegment.get_controlSurfaces().set_spoilers(spoilersType())
    log.debug(py2_mod('AeroTESS Spoiler: Exporting %s Spoilers to CPACS.', py2_str(len(mySpoilers))))
    for spoiler in mySpoilers:
        cpacsComponentSegment.get_controlSurfaces().get_spoilers().add_spoiler(spoiler)

def createSpoilersSBW(parentWingCPACS, parentWingAeroTESS, mySpoiler):
    """
    This is the main export method for the wing's spoilers

    * It assumes a constant absolut chord for all spoilers
    * Spoiler start outboard and move inboard close behind the rearspar
    * They are rectangular

    """
    cpacsPath = '/cpacs/vehicles/aircraft/model/wings/wing[' + parentWingAeroTESS.id + ']'
    cpacsWing = getObjfromXpath(parentWingCPACS, cpacsPath)
    cpacsComponentSegment = cpacsWing.get_componentSegments().get_componentSegment()[0]
    mySpoilers = []
    span = py2_div(parentWingAeroTESS.span.getValue(), 2.0)
    yFus = parentWingAeroTESS.yFuselage.getValue()
    etaFus = py2_div(yFus, span)
    spoilerArea = mySpoiler.refArea.getValue()
    spoilerChord = mySpoiler.chord.getValue()
    spoilerOuterEta = mySpoiler.outerEta.getValue()
    sparOffset = 0.02
    xsis = []
    etas = []
    for i in range(3, 7):
        try:
            xsis.append(float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[i].get_xsi().valueOf_))
            etas.append(float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[i].get_eta().valueOf_))
        except IndexError:
            pass
    xsiSpar_interp = py2_interp1d(etas, xsis)
    outerSpan = (spoilerOuterEta - etaFus) * span
    calcArea = 0.0
    maxInnerArea = (spoilerOuterEta - etaFus) * span * spoilerChord
    innerSpan = 0.0
    while True:
        innerSpan += 0.01
        oldArea = calcArea
        calcArea = innerSpan * spoilerChord
        if abs(spoilerArea - calcArea) < 0.1:
            break
        if innerSpan > (spoilerOuterEta - etaFus) * span:
            log.warning(py2_mod('AeroTESS SPOILER: The spoiler span of the  spoiler exceeds the available span between fuselage and kink, continuing with calcArea = %s', py2_str(calcArea)))
            break
        if oldArea > calcArea:
            log.warning(py2_mod('AeroTESS SPOILER: Spoiler area apparently reached a maximum, continuing with calcArea = %s', py2_str(calcArea)))
            break
    nSpoiler = py2_div(py2_pow(innerSpan, 2), calcArea * 3.0)
    log.debug(py2_mod('AeroTESS SPOILER: Exporting %s Spoiler inside of the kink for an area of %s m2.', (py2_str(nSpoiler), py2_str(calcArea))))
    if nSpoiler <= 1.0:
        outerEtaLE = spoilerOuterEta
        innerEtaLE = spoilerOuterEta - py2_div(outerSpan, span)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
        innerXsiLE = xsiSpar_interp(innerEtaLE) + sparOffset
        spoilerPhi = calcPhiLESpoiler(outerEtaLE, innerEtaLE, outerXsiLE, innerXsiLE, parentWingAeroTESS, cpacsWing)
        deltaEta = sin(spoilerPhi) * spoilerChord
        deltaXsi = cos(spoilerPhi) * spoilerChord
        outerEtaTE = outerEtaLE - py2_div(deltaEta, span)
        outerXsiTE = outerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerEtaTE = innerEtaLE - py2_div(deltaEta, span)
        innerXsiTE = innerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        if innerEtaTE < etaFus:
            innerEtaTE = etaFus
            innerXsiTE = innerXsiLE + py2_div(spoilerChord, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        mySpoilers.append(createSpoiler('Spoiler1', parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
    elif nSpoiler > 1.0 and nSpoiler <= 2.0:
        outerEtaLE = spoilerOuterEta
        innerEtaLE = spoilerOuterEta - py2_div(py2_div(outerSpan, span), 2.0)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
        innerXsiLE = xsiSpar_interp(innerEtaLE) + sparOffset
        spoilerPhi = calcPhiLESpoiler(outerEtaLE, innerEtaLE, outerXsiLE, innerXsiLE, parentWingAeroTESS, cpacsWing)
        deltaEta = sin(spoilerPhi) * spoilerChord
        deltaXsi = cos(spoilerPhi) * spoilerChord
        outerEtaTE = outerEtaLE - py2_div(deltaEta, span)
        outerXsiTE = outerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerEtaTE = innerEtaLE - py2_div(deltaEta, span)
        innerXsiTE = innerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        mySpoilers.append(createSpoiler('Spoiler2', parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
        outerEtaLE = innerEtaLE
        innerEtaLE = spoilerOuterEta - py2_div(outerSpan, span)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
        innerXsiLE = xsiSpar_interp(innerEtaLE) + sparOffset
        spoilerPhi = calcPhiLESpoiler(outerEtaLE, innerEtaLE, outerXsiLE, innerXsiLE, parentWingAeroTESS, cpacsWing)
        deltaEta = sin(spoilerPhi) * spoilerChord
        deltaXsi = cos(spoilerPhi) * spoilerChord
        outerEtaTE = outerEtaLE - py2_div(deltaEta, span)
        outerXsiTE = outerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerEtaTE = innerEtaLE - py2_div(deltaEta, span)
        innerXsiTE = innerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        if innerEtaTE < etaFus:
            innerEtaTE = etaFus
            innerXsiTE = innerXsiLE + py2_div(spoilerChord, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        mySpoilers.append(createSpoiler('Spoiler1', parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
    elif nSpoiler > 2.0:
        n = int(py2_ceil(nSpoiler))
        outerEtaLE = spoilerOuterEta
        innerEtaLE = outerEtaLE - py2_div(py2_div(outerSpan, span), n)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
        innerXsiLE = xsiSpar_interp(innerEtaLE) + sparOffset
        spoilerPhi = calcPhiLESpoiler(outerEtaLE, innerEtaLE, outerXsiLE, innerXsiLE, parentWingAeroTESS, cpacsWing)
        deltaEta = sin(spoilerPhi) * spoilerChord
        deltaXsi = cos(spoilerPhi) * spoilerChord
        outerEtaTE = outerEtaLE - py2_div(deltaEta, span)
        outerXsiTE = outerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerEtaTE = innerEtaLE - py2_div(deltaEta, span)
        innerXsiTE = innerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        mySpoilers.append(createSpoiler('Spoiler' + py2_str(n), parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
        for i in range(2, n):
            outerEtaLE = innerEtaLE
            innerEtaLE = outerEtaLE - py2_div(py2_div(outerSpan, span), n)
            outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
            innerXsiLE = xsiSpar_interp(innerEtaLE) + sparOffset
            spoilerPhi = calcPhiLESpoiler(outerEtaLE, innerEtaLE, outerXsiLE, innerXsiLE, parentWingAeroTESS, cpacsWing)
            deltaEta = sin(spoilerPhi) * spoilerChord
            deltaXsi = cos(spoilerPhi) * spoilerChord
            outerEtaTE = outerEtaLE - py2_div(deltaEta, span)
            outerXsiTE = outerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
            innerEtaTE = innerEtaLE - py2_div(deltaEta, span)
            innerXsiTE = innerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
            mySpoilers.append(createSpoiler('Spoiler' + py2_str(n - i + 1), parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
        outerEtaLE = innerEtaLE
        innerEtaLE = spoilerOuterEta - py2_div(outerSpan, span)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + sparOffset
        innerXsiLE = xsiSpar_interp(innerEtaLE) + sparOffset
        spoilerPhi = calcPhiLESpoiler(outerEtaLE, innerEtaLE, outerXsiLE, innerXsiLE, parentWingAeroTESS, cpacsWing)
        deltaEta = sin(spoilerPhi) * spoilerChord
        deltaXsi = cos(spoilerPhi) * spoilerChord
        outerEtaTE = outerEtaLE - py2_div(deltaEta, span)
        outerXsiTE = outerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerEtaTE = innerEtaLE - py2_div(deltaEta, span)
        innerXsiTE = innerXsiLE + py2_div(deltaXsi, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        if innerEtaTE < etaFus:
            innerEtaTE = etaFus
            innerXsiTE = innerXsiLE + py2_div(spoilerChord, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        mySpoilers.append(createSpoiler('Spoiler1', parentWingAeroTESS.id, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE))
    if type(cpacsComponentSegment.get_controlSurfaces()) == NoneType:
        cpacsComponentSegment.set_controlSurfaces(controlSurfacesType())
    if type(cpacsComponentSegment.get_controlSurfaces().get_spoilers()) == NoneType:
        cpacsComponentSegment.get_controlSurfaces().set_spoilers(spoilersType())
    log.debug(py2_mod('AeroTESS Spoiler: Exporting %s Spoilers to CPACS.', py2_str(len(mySpoilers))))
    for spoiler in mySpoilers:
        cpacsComponentSegment.get_controlSurfaces().get_spoilers().add_spoiler(spoiler)

def createSpoiler(name, parentUID, innerEtaLE, innerEtaTE, innerXsiLE, innerXsiTE, outerEtaLE, outerEtaTE, outerXsiLE, outerXsiTE):
    log.debug(py2_mod('AeroTESS SPOILER: Creating Spoiler: %s', py2_str(name)))
    log.debug(py2_mod('AeroTESS SPOILER: innerEtaLE: %s', py2_str(innerEtaLE)))
    log.debug(py2_mod('AeroTESS SPOILER: innerEtaTE: %s', py2_str(innerEtaTE)))
    log.debug(py2_mod('AeroTESS SPOILER: innerXsiLE: %s', py2_str(innerXsiLE)))
    log.debug(py2_mod('AeroTESS SPOILER: innerXsiTE: %s', py2_str(innerXsiTE)))
    log.debug(py2_mod('AeroTESS SPOILER: outerEtaLE: %s', py2_str(outerEtaLE)))
    log.debug(py2_mod('AeroTESS SPOILER: outerEtaTE: %s', py2_str(outerEtaTE)))
    log.debug(py2_mod('AeroTESS SPOILER: outerXsiLE: %s', py2_str(outerXsiLE)))
    log.debug(py2_mod('AeroTESS SPOILER: outerXsiTE: %s', py2_str(outerXsiTE)))
    myName = stringBaseType(valueOf_=name)
    myDescription = stringBaseType(valueOf_='spoiler from AeroTESS')
    myParentUID = stringUIDBaseType(isLink='True', valueOf_=parentUID)
    myleadingEdgeShape = leadingEdgeShapeType(relHeightLE=doubleBaseType(valueOf_=py2_str(0.75)))
    innerBorder = controlSurfaceBorderSpoilerType(etaLE=doubleBaseType(valueOf_=py2_str(innerEtaLE)), etaTE=doubleBaseType(valueOf_=py2_str(innerEtaTE)), xsiLE=doubleBaseType(valueOf_=py2_str(innerXsiLE)), xsiTE=doubleBaseType(valueOf_=py2_str(innerXsiTE)), leadingEdgeShape=myleadingEdgeShape)
    outerBorder = controlSurfaceBorderSpoilerType(etaLE=doubleBaseType(valueOf_=py2_str(outerEtaLE)), etaTE=doubleBaseType(valueOf_=py2_str(outerEtaTE)), xsiLE=doubleBaseType(valueOf_=py2_str(outerXsiLE)), xsiTE=doubleBaseType(valueOf_=py2_str(outerXsiTE)), leadingEdgeShape=myleadingEdgeShape)
    myOuterShape = controlSurfaceOuterShapeSpoilerType(innerBorder=innerBorder, outerBorder=outerBorder)
    myStructure = wingComponentSegmentStructureType()
    mySpoiler = spoilerType(uID=name + 'UID', name=myName, description=myDescription, parentUID=myParentUID, outerShape=myOuterShape, structure=myStructure)
    createSpoilerStructure(mySpoiler)
    return mySpoiler

def createSpoilerStructure(mySpoiler):
    myUID = mySpoiler.get_uID()
    createShell(mySpoiler, myUID, 'spoiler', thickness=0.005)
    createSpars(mySpoiler, myUID, 'spoiler')
    createRibs(mySpoiler, myUID, 'spoiler', thickness=0.001, nRibs=6)

def calcPhiLESpoiler(outerEta, innerEta, outerXsi, innerXsi, myWing, cpacsWing):
    """
    Calculates the angle phi of the leading edge of a spoiler given
    a combination of eta and xsi coordinates
    """
    span = py2_div(myWing.span.getValue(), 2.0)
    phiLE = myWing.phiLE.getValue()
    deltaY = (outerEta - innerEta) * span
    absInnerX = innerXsi * calcChordLengthAtEta(innerEta, myWing, cpacsWing) + tan(phiLE * rad) * span * innerEta
    absOuterX = outerXsi * calcChordLengthAtEta(outerEta, myWing, cpacsWing) + tan(phiLE * rad) * span * outerEta
    deltaX = absOuterX - absInnerX
    phiSpoilerLE = atan(py2_div(deltaX, deltaY))
    return phiSpoilerLE
