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
from aerotess.core.Lib.CPACS.Export.enums import WING_LOD
from aerotess.core.Lib.CPACS.Export.export import getObjfromXpath
from aerotess.core.Lib.CPACS.cpacs import controlSurfaceBorderTrailingEdgeType, leadingEdgeShapeType, doubleBaseType, trailingEdgeDeviceType, controlSurfacesType, trailingEdgeDevicesType, controlSurfaceOuterShapeTrailingEdgeType, stringBaseType, stringUIDBaseType, wingComponentSegmentStructureType
from aerotess.core.Lib.Log.log import zeroLogger
from math import pi, tan, sqrt, ceil
from types import NoneType
from aerotess.core._py3exp_compat import py2_interp1d
import sys
from aerotess.core.Handler.Parameter import parameter
from aerotess.core.Lib.CPACS.Export.Wing.Structure.functions import createShell, createSpars, createRibs
from aerotess.core.Lib.CPACS.Export.Wing.ControlSurface.Track.track import createTracks
from aerotess.core.Lib.CPACS.Export.Wing.ControlSurface.Path.path import createPath
from aerotess.core.Lib.CPACS.Export.Wing.ControlSurface.CruiseRoller.cruiseRoller import createCruiseRollers
rad = py2_div(pi, 180.0)
log = zeroLogger('Flap')

def calcChordLengthAtEta(eta, parentWingAeroTESS, parentWingCPACS):
    """
    A function to calculate the absolute length of the wings chord depending on the relative eta coordinate. 
    This function is valid for the export case of the adv double trapezoid wing
    The parentWingAeroTESS is a AeroTESS wing component, not a CPACS vile
    """
    cRoot = float(parentWingCPACS.get_sections().get_section()[0].get_transformation().get_scaling().get_x().valueOf_)
    cKink = float(parentWingCPACS.get_sections().get_section()[2].get_transformation().get_scaling().get_x().valueOf_)
    cTip = float(parentWingCPACS.get_sections().get_section()[3].get_transformation().get_scaling().get_x().valueOf_)
    etaFus = py2_div(py2_div(parentWingAeroTESS.yFuselage.getValue(), parentWingAeroTESS.span.getValue()), 2.0)
    etaKink = parentWingAeroTESS.etaKink.getValue()
    if eta <= etaFus:
        return cRoot
    elif eta <= etaKink:
        chord = cRoot + py2_div(cKink - cRoot, etaKink - etaFus) * (eta - etaFus)
        return chord
    elif eta > etaKink and eta < 1.0:
        chord = cKink + py2_div(cTip - cKink, 1.0 - etaKink) * (eta - etaKink)
        return chord
    else:
        log.warning(py2_mod('AeroTESS CHORD: Calculation of chord at eta location called for invalid eta: %s', py2_str(eta)))
        raise ValueError

def createFlaps(parentWingCPACS, parentWingAeroTESS, myFlap, typeOfSeg):
    if typeOfSeg == WING_LOD.SBW or typeOfSeg == WING_LOD.SBWStraight:
        return createFlapsSBW(parentWingCPACS=parentWingCPACS, parentWingAeroTESS=parentWingAeroTESS, myFlap=myFlap)
    elif typeOfSeg == WING_LOD.ADVDOUBLE:
        return createFlapsAdvDoubleTrapezoid(parentWingCPACS=parentWingCPACS, parentWingAeroTESS=parentWingAeroTESS, myFlap=myFlap)
    else:
        return parentWingCPACS

def createFlapsSBW(parentWingCPACS, parentWingAeroTESS, myFlap):
    """
    This is the main export method for the wings flaps for the strut braced wing.

    The SBW does not feature any inner flaps as no kink exists

    @todo: it is possible that the inner flap overlaps the kink area
    """
    cpacsPath = '/cpacs/vehicles/aircraft/model/wings/wing[' + parentWingAeroTESS.id + ']'
    cpacsWing = getObjfromXpath(parentWingCPACS, cpacsPath)
    cpacsComponentSegment = cpacsWing.get_componentSegments().get_componentSegment()[0]
    myFlaps = []
    xsis = []
    etas = []
    for i in range(3, 7):
        try:
            xsis.append(float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[i].get_xsi().valueOf_))
            etas.append(float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[i].get_eta().valueOf_))
        except IndexError:
            pass
    xsiSpar_interp = py2_interp1d(etas, xsis)
    yFus = parentWingAeroTESS.yFuselage.getValue()
    span = py2_div(parentWingAeroTESS.span.getValue(), 2.0)
    etaFus = py2_div(yFus, span)
    etaKink = parentWingAeroTESS.etaKink.getValue()
    cRoot = parentWingAeroTESS.cRoot.getValue()
    cKink = calcChordLengthAtEta(etaKink, parentWingAeroTESS, cpacsWing)
    innerFlapArea = myFlap.refAreaInnerFlap.getValue()
    outerFlapArea = myFlap.refAreaOuterFlap.getValue()
    sparOffset = 0.08
    maxX = py2_div(cRoot * (1.0 - (xsis[0] + sparOffset)), 2.0)
    newOuterFlapArea = innerFlapArea + outerFlapArea
    cRootOuterFlap = cRoot * (1.0 - (xsis[0] + sparOffset))
    calcArea = 0.0
    spanOuterFlap = 0.0
    absSparOffset = sparOffset * cKink
    maxEta = myFlap.maxEta.getValue() - 0.02
    while abs(calcArea - newOuterFlapArea) > 0.1:
        spanOuterFlap += 0.01
        cTipOuterFlap = calcChordLengthAtEta(etaFus + py2_div(spanOuterFlap, span), parentWingAeroTESS, cpacsWing) * (1 - xsiSpar_interp(etaFus + py2_div(spanOuterFlap, span))) - absSparOffset
        oldcalcArea = calcArea
        calcArea = py2_div(spanOuterFlap * (cRootOuterFlap + cTipOuterFlap), 2.0)
        if calcArea < oldcalcArea:
            log.warning('AeroTESS FLAP: Outer Flap Area can not be established decreasing spar offset by 2% chord!')
            sparOffset = sparOffset - 0.02
            calcArea = 0.0
            spanOuterFlap = 0.0
            absSparOffset = sparOffset * cKink
            break
        if py2_div(spanOuterFlap, span) + etaFus > maxEta:
            log.warning('AeroTESS FLAP: Outer Flap overlaps with the aileron decreasing spar offset by 2% chord!')
            sparOffset = sparOffset - 0.02
            calcArea = 0.0
            spanOuterFlap = 0.0
            absSparOffset = sparOffset * cRoot
            break
    while abs(calcArea - newOuterFlapArea) > 0.1:
        spanOuterFlap += 0.01
        cTipOuterFlap = calcChordLengthAtEta(etaFus + py2_div(spanOuterFlap, span), parentWingAeroTESS, cpacsWing) * (1 - xsiSpar_interp(etaFus + py2_div(spanOuterFlap, span))) - absSparOffset
        oldcalcArea = calcArea
        calcArea = py2_div(spanOuterFlap * (cRootOuterFlap + cTipOuterFlap), 2.0)
        if calcArea < oldcalcArea:
            log.warning(py2_mod('AeroTESS FLAP: Outer Flap Area can not be established! Continuing with outerArea = %s', py2_str(calcArea)))
            newOuterFlapArea = calcArea
            break
        if py2_div(spanOuterFlap, span) + etaFus + 0.06 > maxEta:
            log.warning(py2_mod('AeroTESS FLAP: Outer Flap overlaps with the aileron! Continuing with outerArea = %s', py2_str(calcArea)))
            newOuterFlapArea = calcArea
            break
    nOuterFlaps = py2_div(py2_pow(spanOuterFlap, 2.0), newOuterFlapArea * 6.0)
    log.debug(py2_mod('AeroTESS FLAP: Exporting %s Flaps outboard of the engine for an area of %s m2.', (py2_str(nOuterFlaps), py2_str(newOuterFlapArea))))
    if nOuterFlaps <= 1.0:
        innerEtaLE = etaFus + 0.05
        innerXsiLE = xsis[0] + sparOffset
        outerEtaLE = etaFus + 0.05 + py2_div(spanOuterFlap, span)
        outerXsiLE = 1 - py2_div(cTipOuterFlap, calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing))
        innerX = (1.0 - innerXsiLE) * calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = (1.0 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        myFlaps.append(createFlap('outerFlap1', parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, appendInnerCruiseRoller=True, type='flap', innerX=innerX, outerX=outerX))
    elif nOuterFlaps > 1.0 and nOuterFlaps <= 2.0:
        innerEtaLE = etaFus + 0.05
        innerXsiLE = xsis[2] + sparOffset
        outerEtaLE = etaFus + 0.05 + py2_div(spanOuterFlap, 2 * span)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + py2_div(absSparOffset, calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing))
        innerX = (1.0 - innerXsiLE) * calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = (1.0 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        myFlaps.append(createFlap('outerFlap1', parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, type='flap', innerX=innerX, outerX=outerX))
        innerEtaLE = outerEtaLE
        innerXsiLE = outerXsiLE
        outerEtaLE = etaFus + 0.05 + py2_div(spanOuterFlap, span)
        outerXsiLE = 1 - py2_div(cTipOuterFlap, calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing))
        innerX = (1.0 - innerXsiLE) * calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = (1.0 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        myFlaps.append(createFlap('outerFlap2', parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, appendInnerCruiseRoller=True, type='flap', innerX=innerX, outerX=outerX))
    elif nOuterFlaps > 2.0:
        n = int(py2_ceil(nOuterFlaps))
        innerEtaLE = etaFus + 0.05
        innerXsiLE = xsis[2] + sparOffset
        outerEtaLE = etaFus + 0.05 + py2_div(spanOuterFlap, n * span)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + py2_div(absSparOffset, calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing))
        innerX = (1.0 - innerXsiLE) * calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = (1.0 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        myFlaps.append(createFlap('outerFlap1', parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, type='flap', innerX=innerX, outerX=outerX))
        for i in range(2, n):
            innerEtaLE = outerEtaLE
            innerXsiLE = outerXsiLE
            outerEtaLE = innerEtaLE + py2_div(py2_div(spanOuterFlap, n), span)
            outerXsiLE = xsiSpar_interp(outerEtaLE) + py2_div(absSparOffset, calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing))
            innerX = (1.0 - innerXsiLE) * calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
            outerX = (1.0 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
            myFlaps.append(createFlap('outerFlap' + py2_str(i), parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, appendInnerCruiseRoller=True, type='flap', innerX=innerX, outerX=outerX))
        innerEtaLE = outerEtaLE
        innerXsiLE = outerXsiLE
        outerEtaLE = etaFus + 0.05 + py2_div(spanOuterFlap, span)
        outerXsiLE = 1 - py2_div(cTipOuterFlap, calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing))
        innerX = (1.0 - innerXsiLE) * calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = (1.0 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        myFlaps.append(createFlap('outerFlap' + py2_str(n), parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, appendInnerCruiseRoller=True, type='flap', innerX=innerX, outerX=outerX))
    parentWingAeroTESS.spoiler.outerEta = parameter(parent=parentWingAeroTESS.spoiler, name='outerEta', value=outerEtaLE, unit='', status='calc', doc='The outermost eta coordinate of all flaps. This overlaps with the outer eta coordinate of the spoiler')
    spoilerChord = maxX
    parentWingAeroTESS.spoiler.chord = parameter(spoilerChord, 'm', 'calc', 'The absolute chord of the spoiler: 5% of the kink chord length + 50% of the innerFlap Chord length', name='chord', parent=parentWingAeroTESS.spoiler)
    if type(cpacsComponentSegment.get_controlSurfaces()) == NoneType:
        cpacsComponentSegment.set_controlSurfaces(controlSurfacesType())
    if type(cpacsComponentSegment.get_controlSurfaces().get_trailingEdgeDevices()) == NoneType:
        cpacsComponentSegment.get_controlSurfaces().set_trailingEdgeDevices(trailingEdgeDevicesType())
    log.debug(py2_mod('AeroTESS SLAT: Exporting %s Flaps to CPACS.', py2_str(len(myFlaps))))
    for flap in myFlaps:
        cpacsComponentSegment.get_controlSurfaces().get_trailingEdgeDevices().add_trailingEdgeDevice(flap)

def createFlapsAdvDoubleTrapezoid(parentWingCPACS, parentWingAeroTESS, myFlap):
    """
    This is the main export method for the wings flaps
    
    @todo: it is possible that the inner flap overlaps the kink area
    """
    cpacsPath = '/cpacs/vehicles/aircraft/model/wings/wing[' + parentWingAeroTESS.id + ']'
    cpacsWing = getObjfromXpath(parentWingCPACS, cpacsPath)
    cpacsComponentSegment = cpacsWing.get_componentSegments().get_componentSegment()[0]
    myFlaps = []
    xsiSparRoot = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[3].get_xsi().valueOf_)
    xsiSparFuselage = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[4].get_xsi().valueOf_)
    xsiSparKink = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[5].get_xsi().valueOf_)
    xsiSparTip = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[6].get_xsi().valueOf_)
    etaSparRoot = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[3].get_eta().valueOf_)
    etaSparFuselage = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[4].get_eta().valueOf_)
    etaSparKink = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[5].get_eta().valueOf_)
    etaSparTip = float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[6].get_eta().valueOf_)
    xsiSpar_interp = py2_interp1d([etaSparRoot, etaSparFuselage, etaSparKink, etaSparTip], [xsiSparRoot, xsiSparFuselage, xsiSparKink, xsiSparTip])
    yFus = parentWingAeroTESS.yFuselage.getValue()
    span = py2_div(parentWingAeroTESS.span.getValue(), 2.0)
    etaFus = py2_div(yFus, span)
    etaKink = parentWingAeroTESS.etaKink.getValue()
    cRoot = parentWingAeroTESS.cRoot.getValue()
    cKink = calcChordLengthAtEta(etaKink, parentWingAeroTESS, cpacsWing)
    phiLE = parentWingAeroTESS.phiLE.getValue()
    innerFlapArea = myFlap.refAreaInnerFlap.getValue()
    outerFlapArea = myFlap.refAreaOuterFlap.getValue()
    sparOffset = 0.08
    if phiLE > 0.0:
        cInnerFlap = cKink * (1.0 - (xsiSparKink + sparOffset))
    elif phiLE < 0.0:
        cInnerFlap = cRoot * (1.0 - (xsiSparFuselage + 0.2))
    maxX = py2_div(cInnerFlap, 2.0)
    spanInnerFlap = (etaKink - etaFus) * span
    newInnerFlapArea = cInnerFlap * spanInnerFlap
    deltaArea = innerFlapArea - newInnerFlapArea
    nInnerFlaps = py2_div(py2_pow(spanInnerFlap, 2.0), newInnerFlapArea * 9.0)
    log.debug(py2_mod('AeroTESS FLAP: Exporting %s Flaps inside of the engine for an area of %s m2.', (py2_str(nInnerFlaps), py2_str(innerFlapArea))))
    if nInnerFlaps < 1.0:
        innerEtaLE = etaFus
        innerXsiLE = 1.0 - py2_div(cInnerFlap, cRoot)
        outerEtaLE = etaKink
        outerXsiLE = 1.0 - py2_div(cInnerFlap, cKink)
        myFlaps.append(createFlap('innerFlap', parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, type='innerFlap', innerX=maxX, outerX=maxX))
    elif nInnerFlaps > 1.0 and nInnerFlaps <= 2.0:
        innerEtaLE = etaFus
        innerXsiLE = 1.0 - py2_div(cInnerFlap, cRoot)
        outerEtaLE = etaFus + py2_div(etaKink - etaFus, 2.0)
        outerXsiLE = 1.0 - py2_div(cInnerFlap, calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing))
        myFlaps.append(createFlap('innerFlap1', parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, type='innerFlap', innerX=maxX, outerX=maxX))
        innerEtaLE = outerEtaLE
        outerEtaLE = etaKink
        innerXsiLE = outerXsiLE
        outerXsiLE = 1.0 - py2_div(cInnerFlap, cKink)
        myFlaps.append(createFlap('innerFlap2', parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, type='flap', innerX=maxX, outerX=maxX))
    newOuterFlapArea = outerFlapArea + deltaArea
    cRootOuterFlap = cKink * (1.0 - (xsiSparKink + sparOffset))
    calcArea = 0.0
    spanOuterFlap = 0.0
    absSparOffset = sparOffset * cKink
    maxEta = myFlap.maxEta.getValue() - 0.02
    while abs(calcArea - newOuterFlapArea) > 0.1:
        spanOuterFlap += 0.01
        cTipOuterFlap = calcChordLengthAtEta(etaKink + py2_div(spanOuterFlap, span), parentWingAeroTESS, cpacsWing) * (1 - xsiSpar_interp(etaKink + py2_div(spanOuterFlap, span))) - absSparOffset
        oldcalcArea = calcArea
        calcArea = py2_div(spanOuterFlap * (cRootOuterFlap + cTipOuterFlap), 2.0)
        if calcArea < oldcalcArea:
            log.warning('AeroTESS FLAP: Outer Flap Area can not be established decreasing spar offset by 2% chord!')
            sparOffset = sparOffset - 0.02
            calcArea = 0.0
            spanOuterFlap = 0.0
            absSparOffset = sparOffset * cKink
            break
        if py2_div(spanOuterFlap, span) + etaKink > maxEta:
            log.warning('AeroTESS FLAP: Outer Flap overlaps with the aileron decreasing spar offset by 2% chord!')
            sparOffset = sparOffset - 0.02
            calcArea = 0.0
            spanOuterFlap = 0.0
            absSparOffset = sparOffset * cKink
            break
    while abs(calcArea - newOuterFlapArea) > 0.1:
        spanOuterFlap += 0.01
        cTipOuterFlap = calcChordLengthAtEta(etaKink + py2_div(spanOuterFlap, span), parentWingAeroTESS, cpacsWing) * (1 - xsiSpar_interp(etaKink + py2_div(spanOuterFlap, span))) - absSparOffset
        oldcalcArea = calcArea
        calcArea = py2_div(spanOuterFlap * (cRootOuterFlap + cTipOuterFlap), 2.0)
        if calcArea < oldcalcArea:
            log.warning(py2_mod('AeroTESS FLAP: Outer Flap Area can not be established! Continuing with outerArea = %s', py2_str(calcArea)))
            newOuterFlapArea = calcArea
            break
        if py2_div(spanOuterFlap, span) + etaKink > maxEta:
            log.warning(py2_mod('AeroTESS FLAP: Outer Flap overlaps with the aileron! Continuing with outerArea = %s', py2_str(calcArea)))
            newOuterFlapArea = calcArea
            break
    nOuterFlaps = py2_div(py2_pow(spanOuterFlap, 2.0), newOuterFlapArea * 9.0)
    log.debug(py2_mod('AeroTESS FLAP: Exporting %s Flaps outboard of the engine for an area of %s m2.', (py2_str(nOuterFlaps), py2_str(newOuterFlapArea))))
    if nOuterFlaps <= 1.0:
        innerEtaLE = etaKink
        innerXsiLE = xsiSparKink + sparOffset
        outerEtaLE = etaKink + py2_div(spanOuterFlap, span)
        outerXsiLE = 1 - py2_div(cTipOuterFlap, calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing))
        innerX = (1.0 - innerXsiLE) * calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = (1.0 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        myFlaps.append(createFlap('outerFlap1', parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, appendInnerCruiseRoller=True, type='flap', innerX=innerX, outerX=outerX))
    elif nOuterFlaps > 1.0 and nOuterFlaps <= 2.0:
        innerEtaLE = etaKink
        innerXsiLE = xsiSparKink + sparOffset
        outerEtaLE = etaKink + py2_div(spanOuterFlap, 2.0 * span)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + py2_div(absSparOffset, calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing))
        innerX = (1.0 - innerXsiLE) * calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = (1.0 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        myFlaps.append(createFlap('outerFlap1', parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, type='flap', innerX=innerX, outerX=outerX))
        innerEtaLE = outerEtaLE
        innerXsiLE = outerXsiLE
        outerEtaLE = etaKink + py2_div(spanOuterFlap, span)
        outerXsiLE = 1 - py2_div(cTipOuterFlap, calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing))
        innerX = (1.0 - innerXsiLE) * calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = (1.0 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        myFlaps.append(createFlap('outerFlap2', parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, appendInnerCruiseRoller=True, type='flap', innerX=innerX, outerX=outerX))
    elif nOuterFlaps > 2.0:
        n = int(py2_ceil(nOuterFlaps))
        innerEtaLE = etaKink
        innerXsiLE = xsiSparKink + sparOffset
        outerEtaLE = etaKink + py2_div(py2_div(spanOuterFlap, n), span)
        outerXsiLE = xsiSpar_interp(outerEtaLE) + py2_div(absSparOffset, calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing))
        innerX = (1.0 - innerXsiLE) * calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = (1.0 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        myFlaps.append(createFlap('outerFlap1', parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, type='flap', innerX=innerX, outerX=outerX))
        for i in range(2, n):
            innerEtaLE = outerEtaLE
            innerXsiLE = outerXsiLE
            outerEtaLE = innerEtaLE + py2_div(py2_div(spanOuterFlap, n), span)
            outerXsiLE = xsiSpar_interp(outerEtaLE) + py2_div(absSparOffset, calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing))
            innerX = (1.0 - innerXsiLE) * calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
            outerX = (1.0 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
            myFlaps.append(createFlap('outerFlap' + py2_str(i), parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, appendInnerCruiseRoller=True, type='flap', innerX=innerX, outerX=outerX))
        innerEtaLE = outerEtaLE
        innerXsiLE = outerXsiLE
        outerEtaLE = etaKink + py2_div(spanOuterFlap, span)
        outerXsiLE = 1 - py2_div(cTipOuterFlap, calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing))
        innerX = (1.0 - innerXsiLE) * calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = (1.0 - outerXsiLE) * calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing) * 0.5
        myFlaps.append(createFlap('outerFlap' + py2_str(n), parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, appendInnerCruiseRoller=True, type='flap', innerX=innerX, outerX=outerX))
    parentWingAeroTESS.spoiler.outerEta = parameter(outerEtaLE, '', 'calc', 'The outermost eta coordinate of all flaps. This overlaps with the outer eta coordinate of the spoiler', name='outerEta', parent=parentWingAeroTESS.spoiler)
    spoilerChord = 0.05 * cKink + 0.5 * cInnerFlap
    parentWingAeroTESS.spoiler.chord = parameter(spoilerChord, 'm', 'calc', 'The absolute chord of the spoiler: 5% of the kink chord length + 50% of the innerFlap Chord length', name='chord', parent=parentWingAeroTESS.spoiler)
    if type(cpacsComponentSegment.get_controlSurfaces()) == NoneType:
        cpacsComponentSegment.set_controlSurfaces(controlSurfacesType())
    if type(cpacsComponentSegment.get_controlSurfaces().get_trailingEdgeDevices()) == NoneType:
        cpacsComponentSegment.get_controlSurfaces().set_trailingEdgeDevices(trailingEdgeDevicesType())
    log.debug(py2_mod('AeroTESS SLAT: Exporting %s Flaps to CPACS.', py2_str(len(myFlaps))))
    for flap in myFlaps:
        cpacsComponentSegment.get_controlSurfaces().get_trailingEdgeDevices().add_trailingEdgeDevice(flap)

def createFlap(name, parentUID, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, maxX, appendInnerCruiseRoller=False, type='flap', innerX=0.0, outerX=0.0):
    log.debug(py2_mod('AeroTESS FLAP: Creating Flap: %s', py2_str(name)))
    log.debug(py2_mod('AeroTESS FLAP: innerEtaLE: %s', py2_str(innerEtaLE)))
    log.debug(py2_mod('AeroTESS FLAP: outerEtaLE: %s', py2_str(outerEtaLE)))
    log.debug(py2_mod('AeroTESS FLAP: innerXsiLE: %s', py2_str(innerXsiLE)))
    log.debug(py2_mod('AeroTESS FLAP: outerXsiLE: %s', py2_str(outerXsiLE)))
    myName = stringBaseType(None, None, None, name)
    myDescription = stringBaseType(None, None, None, 'innerFlap from AeroTESS')
    myParentUID = stringUIDBaseType(None, None, 'True', None, parentUID)
    myleadingEdgeShape = leadingEdgeShapeType(relHeightLE=doubleBaseType(valueOf_=py2_str(0.2)), xsiUpperSkin=doubleBaseType(valueOf_=py2_str(0.5)), xsiLowerSkin=doubleBaseType(valueOf_=py2_str(0.95)))
    innerBorder = controlSurfaceBorderTrailingEdgeType(etaLE=doubleBaseType(valueOf_=py2_str(innerEtaLE)), etaTE=doubleBaseType(valueOf_=py2_str(innerEtaLE)), xsiLE=doubleBaseType(valueOf_=py2_str(innerXsiLE)), leadingEdgeShape=myleadingEdgeShape)
    outerBorder = controlSurfaceBorderTrailingEdgeType(etaLE=doubleBaseType(valueOf_=py2_str(outerEtaLE)), etaTE=doubleBaseType(valueOf_=py2_str(outerEtaLE)), xsiLE=doubleBaseType(valueOf_=py2_str(outerXsiLE)), leadingEdgeShape=myleadingEdgeShape)
    myOuterShape = controlSurfaceOuterShapeTrailingEdgeType(innerBorder=innerBorder, outerBorder=outerBorder)
    myStructure = wingComponentSegmentStructureType()
    myFlap = trailingEdgeDeviceType(uID=name + 'UID', name=myName, description=myDescription, parentUID=myParentUID, outerShape=myOuterShape, structure=myStructure)
    createFlapStructure(myFlap, maxX, innerXsiLE, outerXsiLE, appendInnerCruiseRoller, type=type, innerX=innerX, outerX=outerX)
    return myFlap

def createFlapStructure(myFlap, maxX=0.4, innerHingeXsi=0.7, outerHingeXsi=0.7, appendInnerCruiseRoller=False, type='flap', innerX=0.0, outerX=0.0):
    myUID = myFlap.get_uID()
    createShell(myFlap, myUID, type, thickness=0.001)
    createSpars(myFlap, myUID, type)
    createRibs(myFlap, myUID, type, thickness=0.001, nRibs=20)
    createTracks(myFlap, type, myUID)
    createPath(myFlap, type, myUID, innerX, outerX, innerHingeXsi, outerHingeXsi)
    if appendInnerCruiseRoller:
        createCruiseRollers(myFlap, 'outerFlap', myUID + '_CR1')
