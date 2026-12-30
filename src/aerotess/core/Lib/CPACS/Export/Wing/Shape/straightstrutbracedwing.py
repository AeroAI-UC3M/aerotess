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
from aerotess.core._py3exp_compat import py2_div, py2_ceil
from math import pi, cos, tan, ceil
from aerotess.core.Lib.CPACS.cpacs import wingSectionsType, positioningsType, doubleBaseType
from aerotess.core.Lib.CPACS.Export.Wing.Shape.functions import createWingSection, createWingSegments
from aerotess.core.Lib.CPACS.Export.export import createPositioning
from aerotess.core.Lib.CPACS.Export.Wing.Structure.functions import createComponentSegment, createSpars, createShell, createRibs, createWingFuselageAttachment, createTanks

def createStraightStrutBracedWing(myWing, id, cTip, cRoot, span, Sref, phiLE, dihedral, twist, xMAC25, etaFus, etaStrut, tcRoot, tcTip, xRoot, strUID):
    """
    This method creates a straight strut braced wing geometry in the 'myWing' parameter.

    straight means that the middle part of the strut is a parallelogram

    @author: Daniel Böhnke
    @param myWing: wings CPACS object
    @param id: the AeroTESS-id of the wing 
    @param cTip: length of chord at wing tip [m]
    @param cRoot: length of chord at wing root [m]
    @param span: span of the wing [m]
    @param Sref: reference area [m^2]
    @param phiLE: sweep angle at the leading edge [deg]
    @param dihedral: dihedralangle of the wing [deg]
    @param twist: twist of the outer wing section [deg]     
    @param etakf: dimensionless span coordinate [-]
    @param strUID: the CPACS-uID of the wing
    """
    mySections = wingSectionsType()
    myPositionings = positioningsType()
    taperRatio = py2_div(cTip, cRoot)
    cRoot = calcWing(b=span, S=Sref, tau=taperRatio, eF=etaFus, eS=etaStrut)
    cStrut = cRoot
    cTip = taperRatio * cRoot
    sweep_rad = py2_div(phiLE, 180.0) * pi
    dihedral_rad = py2_div(dihedral, 180.0) * pi
    length1 = py2_div(etaFus * span, 2.0)
    length2 = py2_div(py2_div(py2_div((etaStrut - etaFus) * span, 2), cos(sweep_rad)), cos(dihedral_rad))
    length3 = py2_div(py2_div(py2_div(span, 2.0) * (1 - etaStrut), cos(sweep_rad)), cos(dihedral_rad))
    incidenceAngle = 4.0
    twist = twist + incidenceAngle
    twistgrad = py2_div(twist, py2_div(span, 2.0))
    twist2 = twistgrad * length2
    twist3 = twist
    createWingSection(mySections, py2_div(tcRoot, 0.09), 0.0, 0.0, 0.0, cRoot, 1.0, cRoot, 0.0, incidenceAngle, 0.0, 'NACA0009', 1, strUID + '_Sec1', strUID + '_Sec1', strUID + '_Sec1')
    createWingSection(mySections, py2_div(tcRoot, 0.18), 0.0, 0.0, 0.0, cRoot, 1.0, cRoot, 0.0, incidenceAngle, 0.0, 'NACA653218', 1, strUID + '_Sec2', strUID + '_Sec2', strUID + '_Sec2')
    createWingSection(mySections, py2_div(tcRoot, 0.18), 0.0, 0.0, 0.0, cStrut, 1.0, cStrut, 0.0, twist2, 0.0, 'NACA653218', 1, strUID + '_Sec3', strUID + '_Sec3', strUID + '_Sec3')
    createWingSection(mySections, py2_div(tcTip, 0.18), 0.0, 0.0, 0.0, cTip, 1.0, cTip, 0.0, twist3, 0.0, 'NACA653218', 1, strUID + '_Sec4', strUID + '_Sec4', strUID + '_Sec4')
    createPositioning(myPositionings, py2_str(id) + '_Pos1', None, py2_str(id) + '_Sec1', 0.0, 0.0, 0.0, id)
    createPositioning(myPositionings, py2_str(id) + '_Pos2', py2_str(id) + '_Sec1', py2_str(id) + '_Sec2', length1, 0.0, 0.0, id)
    createPositioning(myPositionings, py2_str(id) + '_Pos3', py2_str(id) + '_Sec2', py2_str(id) + '_Sec3', length2, phiLE, dihedral, id)
    createPositioning(myPositionings, py2_str(id) + '_Pos4', py2_str(id) + '_Sec3', py2_str(id) + '_Sec4', length3, phiLE, dihedral, id)
    myWing.set_sections(mySections)
    myWing.set_positionings(myPositionings)
    createWingSegments(myWing, strUID, 3)
    createComponentSegment(myWing, strUID)
    nouterRibs = int(py2_ceil(py2_div(py2_div((0.95 - etaFus - 0.05) * span, 2.0), 0.8)))
    createRibs(myWing.get_componentSegments().get_componentSegment()[0], strUID, 'strutBracedWing', etaFus=etaFus, nRibs=nouterRibs, etaStrut=etaStrut, span=py2_div(span, 2.0), phi25=phiLE)
    createSpars(myWing.get_componentSegments().get_componentSegment()[0], strUID, 'strutBracedWing', etaFus=etaFus, cTip=cTip, cRoot=cRoot)
    createShell(myWing.get_componentSegments().get_componentSegment()[0], strUID, 'strutBracedWing')
    iRib = int(py2_div(span * (0.9 - etaStrut), 2 * 0.8)) - 1
    if iRib == 1:
        iRib = 2
    createTanks(myWing.get_componentSegments().get_componentSegment()[0], strUID, typeOfSeg='strutBracedWing', nRib=iRib)
    createWingFuselageAttachment(myWing.get_componentSegments().get_componentSegment()[0], strUID, 'advDoubletrapezoid')
    myWing.get_transformation().get_translation().set_x(doubleBaseType(valueOf_=py2_str(xRoot)))

def calcWing(b=0.0, S=0.0, tau=0.0, eF=0.0, eS=0.0):
    """
    This method calculates the 'missing' wing parameters.
    @author: Daniel Böhnke
    """
    return py2_div(S, b * eF + b * (eS - eF) + 0.5 * b * (1 - eS) * (1 + tau))
