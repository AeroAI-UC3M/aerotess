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
# Modified by the AeroTESS project (UC3M): Python 3 and corrections, see src/aerotess/corrected/MODIFICATIONS.md
from aerotess.corrected._py3exp_compat import py2_str
from aerotess.corrected._py3exp_compat import py2_div
from math import pi, tan
from types import NoneType
from aerotess.corrected.Lib.CPACS.Export.export import getObjfromXpath
from aerotess.corrected.Lib.CPACS.cpacs import stringBaseType, controlSurfaceOuterShapeTrailingEdgeType, materialDefinitionType, wingSkinType, wingStringerType, wingShellType, wingComponentSegmentStructureType
from aerotess.corrected.Lib.CPACS.cpacs import stringUIDBaseType
from aerotess.corrected.Lib.CPACS.cpacs import controlSurfaceBorderTrailingEdgeType, leadingEdgeShapeType, doubleBaseType, trailingEdgeDeviceType, controlSurfacesType, trailingEdgeDevicesType
from aerotess.corrected.Lib.CPACS.Export.Wing.ControlSurface.Flap.Flap import calcChordLengthAtEta
from aerotess.corrected.Lib.CPACS.Export.Wing.Structure.functions import createShell, createSpars, createRibs
from aerotess.corrected.Lib.CPACS.Export.Wing.ControlSurface.Path.path import createPath
from aerotess.corrected.Lib.CPACS.Export.Wing.ControlSurface.Track.track import createTracks
from aerotess.corrected.Lib.CPACS.Export.Wing.ControlSurface.Actuators.actuators import createActuators
from aerotess.corrected._py3exp_compat import py2_interp1d
from aerotess.corrected.Handler.Parameter import parameter
rad = pi / 180.0

def createAileron(parentWingCPACS, parentWingAeroTESS, myAileron):
    """
    This is the main export method for the wings aileron
    """
    cpacsPath = '/cpacs/vehicles/aircraft/model/wings/wing[' + parentWingAeroTESS.id + ']'
    cpacsWing = getObjfromXpath(parentWingCPACS, cpacsPath)
    cpacsComponentSegment = cpacsWing.get_componentSegments().get_componentSegment()[0]
    myName = stringBaseType(None, None, None, 'aileron')
    myDescription = stringBaseType(None, None, None, 'aileron from AeroTESS')
    myParentUID = stringUIDBaseType(None, None, 'True', None, 'wing_Cseg')
    xsis = []
    etas = []
    for i in range(3, 7):
        try:
            xsis.append(float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[i].get_xsi().valueOf_))
            etas.append(float(cpacsComponentSegment.get_structure().get_spars().get_sparPositions().get_sparPosition()[i].get_eta().valueOf_))
        except IndexError:
            pass
    xsiSpar_interp = py2_interp1d(etas, xsis)
    sparOffset = 0.1
    wingSpan = parentWingAeroTESS.span.getValue() / 2.0
    outerEtaLE = 0.96
    outerXsiLE = xsiSpar_interp(0.96) + sparOffset
    outerWingChord = calcChordLengthAtEta(outerEtaLE, parentWingAeroTESS, cpacsWing)
    cTip = (1 - outerXsiLE) * outerWingChord
    aileronArea = parentWingAeroTESS.aileron.refArea.getValue()
    delta = 0.01
    calcArea = 0.0
    while abs(calcArea - aileronArea) > 0.1:
        if delta > outerEtaLE:
            parentWingAeroTESS.log.warning('AeroTESS EXPORT: Cannot determine the span of the aileron')
            parentWingAeroTESS.log.warning('AeroTESS EXPORT: aileronArea= ' + py2_str(aileronArea))
            parentWingAeroTESS.log.warning('AeroTESS EXPORT: Decreasing Spar Offset')
            sparOffset = sparOffset - 0.02
            delta = 0.01
        innerEtaLE = outerEtaLE - delta
        innerXsiLE = xsiSpar_interp(innerEtaLE) + sparOffset
        innerWingChord = calcChordLengthAtEta(innerEtaLE, parentWingAeroTESS, cpacsWing)
        cRoot = (1 - innerXsiLE) * innerWingChord
        calcArea = py2_div(cTip + cRoot, 2) * (outerEtaLE - innerEtaLE) * wingSpan
        delta += 0.005
    myleadingEdgeShape = leadingEdgeShapeType(relHeightLE=doubleBaseType(valueOf_=py2_str(0.5)), xsiUpperSkin=doubleBaseType(valueOf_=py2_str(0.85)), xsiLowerSkin=doubleBaseType(valueOf_=py2_str(0.85)))
    innerBorder = controlSurfaceBorderTrailingEdgeType(etaLE=doubleBaseType(valueOf_=py2_str(innerEtaLE)), etaTE=doubleBaseType(valueOf_=py2_str(innerEtaLE)), xsiLE=doubleBaseType(valueOf_=py2_str(innerXsiLE)), leadingEdgeShape=myleadingEdgeShape)
    outerBorder = controlSurfaceBorderTrailingEdgeType(etaLE=doubleBaseType(valueOf_=py2_str(outerEtaLE)), etaTE=doubleBaseType(valueOf_=py2_str(outerEtaLE)), xsiLE=doubleBaseType(valueOf_=py2_str(outerXsiLE)), leadingEdgeShape=myleadingEdgeShape)
    myOuterShape = controlSurfaceOuterShapeTrailingEdgeType(innerBorder=innerBorder, outerBorder=outerBorder)
    myStructure = wingComponentSegmentStructureType()
    cpacsAileron = trailingEdgeDeviceType(uID='aileronUID', name=myName, description=myDescription, parentUID=myParentUID, outerShape=myOuterShape, structure=myStructure)
    createAileronStructure(cpacsAileron)
    parentWingAeroTESS.flap.maxEta = parameter(name='maxEta', value=innerEtaLE, doc='This it the inner position of the aileron, the flap may not exceed it')
    deltaEta = outerEtaLE - innerEtaLE
    innerParentXsi = xsiSpar_interp(innerEtaLE + 0.3 * deltaEta) + 0.02
    outerParentXsi = xsiSpar_interp(innerEtaLE + 0.7 * deltaEta) + 0.02
    createPath(cpacsAileron, 'aileron')
    createTracks(cpacsAileron, 'aileron')
    createActuators(cpacsAileron, 'aileron', [innerParentXsi, outerParentXsi])
    if type(cpacsComponentSegment.get_controlSurfaces()) == NoneType:
        cpacsComponentSegment.set_controlSurfaces(controlSurfacesType())
    if type(cpacsComponentSegment.get_controlSurfaces().get_trailingEdgeDevices()) == NoneType:
        cpacsComponentSegment.get_controlSurfaces().set_trailingEdgeDevices(trailingEdgeDevicesType())
    cpacsComponentSegment.get_controlSurfaces().get_trailingEdgeDevices().add_trailingEdgeDevice(cpacsAileron)

def createAileronStructure(myAileron):
    createShell(myAileron, 'aileronUID', 'aileron', thickness=0.001)
    createSpars(myAileron, 'aileronUID', 'aileron')
    createRibs(myAileron, 'aileronUID', 'aileron', thickness=0.001, pitch=0.25)
