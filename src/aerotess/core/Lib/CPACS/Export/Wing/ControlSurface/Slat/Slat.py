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
from aerotess.core.Lib.CPACS.cpacs import controlSurfaceBorderLeadingEdgeType, leadingEdgeShapeType, doubleBaseType, controlSurfacesType, controlSurfaceOuterShapeLeadingEdgeType, stringBaseType, leadingEdgeDevicesType, leadingEdgeDeviceType, stringUIDBaseType
from math import pi, ceil
from types import NoneType
from aerotess.core.Lib.Log.log import zeroLogger
from aerotess.core.Lib.CPACS.Export.Wing.ControlSurface.Path.path import createPath
rad = py2_div(pi, 180.0)
log = zeroLogger('Slat')

def createSlats(parentWingCPACS, parentWingAeroTESS, mySlat):
    """
    This is the main export method for the wing's slats
    It assumes a constant absolut chord for all slats.
    At the engine position a 5% span gap is included for the slats
    Slats end 5% prior to the wing tip
    """
    cpacsPath = '/cpacs/vehicles/aircraft/model/wings/wing[' + parentWingAeroTESS.id + ']'
    cpacsWing = getObjfromXpath(parentWingCPACS, cpacsPath)
    cpacsComponentSegment = cpacsWing.get_componentSegments().get_componentSegment()[0]
    mySlats = []
    yFus = parentWingAeroTESS.yFuselage.getValue()
    span = py2_div(parentWingAeroTESS.span.getValue(), 2.0)
    etaFus = py2_div(yFus, span)
    slatArea = mySlat.refArea.getValue()
    cSlat = py2_div(slatArea, (1.0 - etaFus - 0.1) * span)
    if cSlat > calcChordLengthAtEta(etaFus, parentWingAeroTESS, cpacsWing) * 0.075:
        log.warning("AeroTESS SLAT: The slat chord is larger than 7.5% of the wing's chord at the fuselage intersection.")
    etaEngine = parentWingAeroTESS.etaEngine.getValue()
    innerSpan = span * (etaEngine - 0.025 - etaFus)
    innerArea = innerSpan * cSlat
    nInnerSlats = py2_div(py2_pow(innerSpan, 2.0), innerArea * 5.5)
    log.debug(py2_mod('AeroTESS SLAT: Exporting %s Slats inside of the engine for an area of %s m2.', (py2_str(nInnerSlats), py2_str(innerArea))))
    if nInnerSlats <= 1.0:
        innerEtaTE = etaFus
        innerXsiTE = py2_div(cSlat, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        outerEtaTE = etaFus + py2_div(innerSpan, span)
        outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        mySlats.append(createSlat('InnerSlat1', parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
    elif nInnerSlats > 1.0 and nInnerSlats < 2.0:
        innerEtaTE = etaFus
        innerXsiTE = py2_div(cSlat, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        outerEtaTE = etaFus + py2_div(py2_div(innerSpan, 2.0), span)
        outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        mySlats.append(createSlat('InnerSlat1', parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
        innerEtaLE = outerEtaTE
        innerXsiLE = outerXsiTE
        outerEtaLE = etaFus + py2_div(innerSpan, span)
        outerXsiLE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        mySlats.append(createSlat('InnerSlat2', parentWingAeroTESS.id, innerEtaLE, innerXsiLE, outerEtaLE, outerXsiLE, innerX=innerX, outerX=outerX))
    else:
        log.warning('AeroTESS EXPORT: Need more inner slats')
    slatArea = slatArea - innerArea
    calcArea = 0.0
    spanSlat = 0.0
    while abs(calcArea - slatArea) > 0.5:
        spanSlat += 0.01
        calcArea = spanSlat * cSlat
    nSlats = py2_div(py2_pow(spanSlat, 2.0), slatArea * 5.5)
    log.debug(py2_mod('AeroTESS SLAT: Exporting %s Slats outboard of the engine for an area of %s m2.', (py2_str(nSlats), py2_str(slatArea))))
    if nSlats <= 1.0:
        innerEtaTE = etaEngine + 0.025
        innerXsiTE = py2_div(cSlat, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        outerEtaTE = innerEtaTE + py2_div(spanSlat, span)
        outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        mySlats.append(createSlat('OuterSlat1', parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
    elif nSlats > 1.0 and nSlats < 2.0:
        innerEtaTE = etaEngine + 0.025
        innerXsiTE = py2_div(cSlat, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        outerEtaTE = innerEtaTE + py2_div(py2_div(spanSlat, 2.0), span)
        outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        mySlats.append(createSlat('OuterSlat1', parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
        innerEtaTE = outerEtaTE
        innerXsiTE = outerXsiTE
        outerEtaTE = innerEtaTE + py2_div(spanSlat, span)
        outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        mySlats.append(createSlat('OuterSlat2', parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
    else:
        n = int(py2_ceil(nSlats))
        innerEtaTE = etaEngine + 0.025
        innerXsiTE = py2_div(cSlat, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        outerEtaTE = innerEtaTE + py2_div(py2_div(spanSlat, n), span)
        outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        mySlats.append(createSlat('OuterSlat1', parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
        for i in range(2, n):
            innerEtaTE = outerEtaTE
            innerXsiTE = outerXsiTE
            outerEtaTE = innerEtaTE + py2_div(py2_div(spanSlat, n), span)
            outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
            innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
            outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
            mySlats.append(createSlat('OuterSlat' + py2_str(i), parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
        innerEtaTE = outerEtaTE
        innerXsiTE = outerXsiTE
        outerEtaTE = innerEtaTE + py2_div(py2_div(spanSlat, n), span)
        outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        mySlats.append(createSlat('OuterSlat' + py2_str(n), parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
    if type(cpacsComponentSegment.get_controlSurfaces()) == NoneType:
        cpacsComponentSegment.set_controlSurfaces(controlSurfacesType())
    if type(cpacsComponentSegment.get_controlSurfaces().get_leadingEdgeDevices()) == NoneType:
        cpacsComponentSegment.get_controlSurfaces().set_leadingEdgeDevices(leadingEdgeDevicesType())
    log.debug(py2_mod('AeroTESS SLAT: Exporting %s Slats to CPACS.', py2_str(len(mySlats))))
    for slat in mySlats:
        cpacsComponentSegment.get_controlSurfaces().get_leadingEdgeDevices().add_leadingEdgeDevice(slat)

def createSlatsSBW(parentWingCPACS, parentWingAeroTESS, mySlat):
    """
    This is the main export method for the wing's slats
    It assumes a constant absolut chord for all slats.
    At the engine position a 5% span gap is included for the slats
    Slats end 5% prior to the wing tip
    """
    cpacsPath = '/cpacs/vehicles/aircraft/model/wings/wing[' + parentWingAeroTESS.id + ']'
    cpacsWing = getObjfromXpath(parentWingCPACS, cpacsPath)
    cpacsComponentSegment = cpacsWing.get_componentSegments().get_componentSegment()[0]
    mySlats = []
    yFus = parentWingAeroTESS.yFuselage.getValue()
    span = py2_div(parentWingAeroTESS.span.getValue(), 2.0)
    etaFus = py2_div(yFus, span)
    slatArea = mySlat.refArea.getValue()
    cSlat = py2_div(slatArea, (1.0 - etaFus - 0.1) * span)
    if cSlat > calcChordLengthAtEta(etaFus, parentWingAeroTESS, cpacsWing) * 0.075:
        log.warning("AeroTESS SLAT: The slat chord is larger than 7.5% of the wing's chord at the fuselage intersection.")
    calcArea = 0.0
    spanSlat = 0.0
    while abs(calcArea - slatArea) > 0.5:
        spanSlat += 0.01
        calcArea = spanSlat * cSlat
    nSlats = py2_div(py2_pow(spanSlat, 2.0), slatArea * 5.5)
    log.debug(py2_mod('AeroTESS SLAT: Exporting %s Slats outboard of the engine for an area of %s m2.', (py2_str(nSlats), py2_str(slatArea))))
    if nSlats <= 1.0:
        innerEtaTE = etaFus + 0.025
        innerXsiTE = py2_div(cSlat, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        outerEtaTE = innerEtaTE + py2_div(spanSlat, span)
        outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        mySlats.append(createSlat('Slat1', parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
    elif nSlats > 1.0 and nSlats < 2.0:
        innerEtaTE = etaFus + 0.025
        innerXsiTE = py2_div(cSlat, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        outerEtaTE = innerEtaTE + py2_div(py2_div(spanSlat, 2.0), span)
        outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        mySlats.append(createSlat('Slat1', parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
        innerEtaTE = outerEtaTE
        innerXsiTE = outerXsiTE
        outerEtaTE = innerEtaTE + py2_div(spanSlat, span)
        outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        mySlats.append(createSlat('Slat2', parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
    else:
        n = int(py2_ceil(nSlats))
        innerEtaTE = etaFus + 0.025
        innerXsiTE = py2_div(cSlat, calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing))
        outerEtaTE = innerEtaTE + py2_div(py2_div(spanSlat, n), span)
        outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        mySlats.append(createSlat('Slat1', parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
        for i in range(2, n):
            innerEtaTE = outerEtaTE
            innerXsiTE = outerXsiTE
            outerEtaTE = innerEtaTE + py2_div(py2_div(spanSlat, n), span)
            outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
            innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
            outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
            mySlats.append(createSlat('Slat' + py2_str(i), parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
        innerEtaTE = outerEtaTE
        innerXsiTE = outerXsiTE
        outerEtaTE = innerEtaTE + py2_div(py2_div(spanSlat, n), span)
        outerXsiTE = py2_div(cSlat, calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing))
        innerX = innerXsiTE * calcChordLengthAtEta(innerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        outerX = outerXsiTE * calcChordLengthAtEta(outerEtaTE, parentWingAeroTESS, cpacsWing) * 0.5
        mySlats.append(createSlat('Slat' + py2_str(n), parentWingAeroTESS.id, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX=innerX, outerX=outerX))
    if type(cpacsComponentSegment.get_controlSurfaces()) == NoneType:
        cpacsComponentSegment.set_controlSurfaces(controlSurfacesType())
    if type(cpacsComponentSegment.get_controlSurfaces().get_leadingEdgeDevices()) == NoneType:
        cpacsComponentSegment.get_controlSurfaces().set_leadingEdgeDevices(leadingEdgeDevicesType())
    log.debug(py2_mod('AeroTESS SLAT: Exporting %s Slats to CPACS.', py2_str(len(mySlats))))
    for slat in mySlats:
        cpacsComponentSegment.get_controlSurfaces().get_leadingEdgeDevices().add_leadingEdgeDevice(slat)

def createSlat(name, parentUID, innerEtaTE, innerXsiTE, outerEtaTE, outerXsiTE, innerX, outerX):
    log.debug(py2_mod('AeroTESS SLAT: Creating Slat: %s', py2_str(name)))
    log.debug(py2_mod('AeroTESS SLAT: innerEtaTE: %s', py2_str(innerEtaTE)))
    log.debug(py2_mod('AeroTESS SLAT: outerEtaTE: %s', py2_str(outerEtaTE)))
    log.debug(py2_mod('AeroTESS SLAT: innerXsiTE: %s', py2_str(innerXsiTE)))
    log.debug(py2_mod('AeroTESS SLAT: outerXsiTE: %s', py2_str(outerXsiTE)))
    myName = stringBaseType(valueOf_=name)
    myDescription = stringBaseType(valueOf_='slat from AeroTESS')
    myParentUID = stringUIDBaseType(isLink='True', valueOf_=parentUID)
    myleadingEdgeShape = leadingEdgeShapeType(relHeightLE=doubleBaseType(valueOf_=py2_str(0.5)), xsiUpperSkin=doubleBaseType(valueOf_=py2_str(0.85)), xsiLowerSkin=doubleBaseType(valueOf_=py2_str(0.85)))
    innerBorder = controlSurfaceBorderLeadingEdgeType(etaLE=doubleBaseType(valueOf_=py2_str(innerEtaTE)), xsiTEUpper=doubleBaseType(valueOf_=py2_str(innerXsiTE)), xsiTELower=doubleBaseType(valueOf_=py2_str(0.02)), leadingEdgeShape=myleadingEdgeShape)
    outerBorder = controlSurfaceBorderLeadingEdgeType(etaLE=doubleBaseType(valueOf_=py2_str(outerEtaTE)), xsiTEUpper=doubleBaseType(valueOf_=py2_str(outerXsiTE)), xsiTELower=doubleBaseType(valueOf_=py2_str(0.02)), leadingEdgeShape=myleadingEdgeShape)
    myOuterShape = controlSurfaceOuterShapeLeadingEdgeType(innerBorder=innerBorder, outerBorder=outerBorder)
    mySlat = leadingEdgeDeviceType(uID=name + 'UID', name=myName, description=myDescription, parentUID=myParentUID, outerShape=myOuterShape)
    createPath(mySlat, typeOfSeg='slat', uID=name + 'UID', innerX=innerX, outerX=outerX, innerHingeXsi=0.5, outerHingeXsi=0.5)
    return mySlat
