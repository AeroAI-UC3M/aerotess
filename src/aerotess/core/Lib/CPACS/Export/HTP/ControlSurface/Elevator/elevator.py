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
from aerotess.core._py3exp_compat import py2_str
from aerotess.core._py3exp_compat import py2_div
from math import pi, tan
from types import NoneType
from aerotess.core.Lib.CPACS.Export.Wing.ControlSurface.Path.path import createPath
from aerotess.core.Lib.CPACS.Export.export import getObjfromXpath
from aerotess.core.Lib.CPACS.cpacs import stringBaseType
from aerotess.core.Lib.CPACS.cpacs import stringUIDBaseType
from aerotess.core.Lib.CPACS.cpacs import controlSurfaceOuterShapeTrailingEdgeType
from aerotess.core.Lib.CPACS.cpacs import controlSurfaceBorderTrailingEdgeType, leadingEdgeShapeType, doubleBaseType, trailingEdgeDeviceType, controlSurfacesType, trailingEdgeDevicesType
rad = py2_div(pi, 180.0)

def createElevator(parentHtpCPACS, parentHtpAeroTESS, myElevator):
    """
    This is the main export method for the htp elevator
    """
    cpacsPath = '/cpacs/vehicles/aircraft/model/wings/wing[' + parentHtpAeroTESS.id + ']'
    cpacsHtp = getObjfromXpath(parentHtpCPACS, cpacsPath)
    cpacsComponentSegment = cpacsHtp.get_componentSegments().get_componentSegment()[0]
    myName = stringBaseType(None, None, None, 'elevator')
    myDescription = stringBaseType(None, None, None, 'elevator from AeroTESS')
    myParentUID = stringUIDBaseType(None, None, 'True', None, parentHtpAeroTESS.id)
    htpSpan = py2_div(parentHtpAeroTESS.span.getValue(), 2.0)
    innerEtaLE = py2_div(myElevator.rootYLocation.getValue(), htpSpan)
    cTipHtp = parentHtpAeroTESS.cTip.getValue()
    cRootHtp = parentHtpAeroTESS.cRoot.getValue()
    cInnerWing = cRootHtp - (cRootHtp - cTipHtp) * innerEtaLE
    innerXsiLE = 1 - py2_div(myElevator.cRoot.getValue(), cInnerWing)
    if innerXsiLE < 0.2:
        parentHtpAeroTESS.log.warning('AeroTESS EXPORT: The Elevator tap inner border is larger than the available chord')
        parentHtpAeroTESS.log.warning('AeroTESS EXPORT: The Elevator tap inner border is now set to 0.1')
        innerXsiLE = 0.2
    outerEtaLE = innerEtaLE + py2_div(myElevator.span.getValue(), htpSpan)
    cOuterWing = cRootHtp - (cRootHtp - cTipHtp) * outerEtaLE
    outerXsiLE = 1 - py2_div(myElevator.cTip.getValue(), cOuterWing)
    if outerXsiLE < 0.2:
        parentHtpAeroTESS.log.warning('AeroTESS EXPORT: The Elevator tap outer border is larger than the available chord')
        parentHtpAeroTESS.log.warning('AeroTESS EXPORT: The Elevator tap outer border is now set to 0.1')
        outerXsiLE = 0.2
    myleadingEdgeShape = leadingEdgeShapeType(relHeightLE=doubleBaseType(valueOf_=py2_str(0.5)), xsiUpperSkin=doubleBaseType(valueOf_=py2_str(0.85)), xsiLowerSkin=doubleBaseType(valueOf_=py2_str(0.85)))
    innerBorder = controlSurfaceBorderTrailingEdgeType(etaLE=doubleBaseType(valueOf_=py2_str(innerEtaLE)), xsiLE=doubleBaseType(valueOf_=py2_str(innerXsiLE)), leadingEdgeShape=myleadingEdgeShape)
    outerBorder = controlSurfaceBorderTrailingEdgeType(etaLE=doubleBaseType(valueOf_=py2_str(outerEtaLE)), xsiLE=doubleBaseType(valueOf_=py2_str(outerXsiLE)), leadingEdgeShape=myleadingEdgeShape)
    myOuterShape = controlSurfaceOuterShapeTrailingEdgeType(innerBorder=innerBorder, outerBorder=outerBorder)
    cpacsElevator = trailingEdgeDeviceType(uID='elevatorUID', name=myName, description=myDescription, parentUID=myParentUID, outerShape=myOuterShape)
    createPath(cpacsElevator, 'elevator')
    if type(cpacsComponentSegment.get_controlSurfaces()) == NoneType:
        cpacsComponentSegment.set_controlSurfaces(controlSurfacesType())
    if type(cpacsComponentSegment.get_controlSurfaces().get_trailingEdgeDevices()) == NoneType:
        cpacsComponentSegment.get_controlSurfaces().set_trailingEdgeDevices(trailingEdgeDevicesType())
    cpacsComponentSegment.get_controlSurfaces().get_trailingEdgeDevices().add_trailingEdgeDevice(cpacsElevator)

def createStabilizer(parentHtpCPACS, parentHtpAeroTESS, myElevator):
    """
    This is the main export method for the stabilizer, i.e. the whole htp as control surface
    """
    cpacsPath = '/cpacs/vehicles/aircraft/model/wings/wing[' + parentHtpAeroTESS.id + ']'
    cpacsHtp = getObjfromXpath(parentHtpCPACS, cpacsPath)
    cpacsComponentSegment = cpacsHtp.get_componentSegments().get_componentSegment()[0]
    myName = stringBaseType(None, None, None, 'stabilizer')
    myDescription = stringBaseType(None, None, None, 'stabilizer exported from AeroTESS')
    myParentUID = stringUIDBaseType(None, None, 'True', None, parentHtpAeroTESS.id)
    innerEtaLE = 0.0
    innerXsiLE = 0.0
    outerEtaLE = 1.0
    outerXsiLE = 0.0
    innerBorder = controlSurfaceBorderTrailingEdgeType(etaLE=doubleBaseType(valueOf_=py2_str(innerEtaLE)), xsiLE=doubleBaseType(valueOf_=py2_str(innerXsiLE)))
    outerBorder = controlSurfaceBorderTrailingEdgeType(etaLE=doubleBaseType(valueOf_=py2_str(outerEtaLE)), xsiLE=doubleBaseType(valueOf_=py2_str(outerXsiLE)))
    myOuterShape = controlSurfaceOuterShapeTrailingEdgeType(innerBorder=innerBorder, outerBorder=outerBorder)
    cpacsStabilizer = trailingEdgeDeviceType(uID='stabilizerUID', name=myName, description=myDescription, parentUID=myParentUID, outerShape=myOuterShape)
    createPath(cpacsStabilizer, 'stabilizer')
    if type(cpacsComponentSegment.get_controlSurfaces()) == NoneType:
        cpacsComponentSegment.set_controlSurfaces(controlSurfacesType())
    if type(cpacsComponentSegment.get_controlSurfaces().get_trailingEdgeDevices()) == NoneType:
        cpacsComponentSegment.get_controlSurfaces().set_trailingEdgeDevices(trailingEdgeDevicesType())
    cpacsComponentSegment.get_controlSurfaces().get_trailingEdgeDevices().add_trailingEdgeDevice(cpacsStabilizer)
