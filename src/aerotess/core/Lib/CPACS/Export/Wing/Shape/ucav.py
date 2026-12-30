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
from aerotess.core._py3exp_compat import py2_div, py2_pow
from math import pi, sin, sqrt, cos, tan
from aerotess.core.Lib.CPACS.cpacs import wingSectionsType, positioningsType
from aerotess.core.Lib.CPACS.Export.Wing.Shape.functions import createWingSection, createWingSegments
from aerotess.core.Lib.CPACS.Export.export import createPositioning
rad = py2_div(pi, 180.0)

def createUCAVWing(myWing, id, cTip, cRoot, span, Sref, phiLE, dihedral, etakf, strUID):
    """
    This method creates a ucav wing geometry in the 'myWing' parameter.
    @param myWing: wings CPACS object
    @param cTip: length of chord at wing tip [m]
    @param cRoot: length of chord at wing root [m]
    @param span: span of the wing [m]
    @param Sref: reference area [m^2]
    @param phiLE: sweep angle at the leading edge [deg]
    @param dihedral: dihedralangle of the wing [deg] 
    @param etakf: dimensionless span coordinate [-]
    @param strUID: 
    """
    mySections = wingSectionsType()
    myPositionings = positioningsType()
    cRoot, cKink, cTip, etaD = calcWing(span, Sref, phiLE, etakf)
    createWingSection(mySections, 0.0, 0.0, 0.0, cRoot, 1.0, cRoot, 0.0, 0.0, 0.0, 'NACA0000', 1, strUID + '_Sec1', strUID + '_Sec1', strUID + '_Sec1')
    createWingSection(mySections, 0.0, 0.0, 0.0, cKink, 1.0, cKink, 0.0, 0.0, 0.0, 'NACA0000', 1, strUID + '_Sec2', strUID + '_Sec2', strUID + '_Sec2')
    createWingSection(mySections, 0.0, 0.0, 0.0, cTip, 1.0, cTip, 0.0, 0.0, 0.0, 'NACA0000', 1, strUID + '_Sec3', strUID + '_Sec3', strUID + '_Sec3')
    createWingSection(mySections, 0.0, 0.0, 0.0, 0.01, 1.0, 0.01, 0.0, 0.0, 0.0, 'NACA0000', 1, strUID + '_Sec4', strUID + '_Sec4', strUID + '_Sec4')
    sweep_rad = py2_div(phiLE, 180.0) * pi
    dihedral_rad = py2_div(dihedral, 180.0) * pi
    length1 = py2_div(py2_div(py2_div(etakf * span, 2.0), cos(sweep_rad)), cos(dihedral_rad))
    length2 = py2_div(py2_div(py2_div(span, 2.0) * (1 - etakf - etaD), cos(sweep_rad)), cos(dihedral_rad))
    length3 = py2_div(py2_div(py2_div(span, 2.0) * etaD, cos(sweep_rad)), cos(dihedral_rad))
    createPositioning(myPositionings, py2_str(id) + '_Pos1', None, py2_str(id) + '_Sec1', 0.0, 0.0, 0.0, id)
    createPositioning(myPositionings, py2_str(id) + '_Pos2', py2_str(id) + '_Sec1', py2_str(id) + '_Sec2', length1, phiLE, dihedral, id)
    createPositioning(myPositionings, py2_str(id) + '_Pos3', py2_str(id) + '_Sec2', py2_str(id) + '_Sec3', length2, phiLE, dihedral, id)
    createPositioning(myPositionings, py2_str(id) + '_Pos4', py2_str(id) + '_Sec3', py2_str(id) + '_Sec4', length3, phiLE, dihedral, id)
    myWing.set_sections(mySections)
    myWing.set_positionings(myPositionings)
    createWingSegments(myWing, strUID, 3)

def calcWing(span, Sref, phiLE, etakf):
    """
    This method calculates the 'missing' wing parameters.
    @param span: span of the wing [m]
    @param Sref: reference area [m^2]
    @param taperRatio: 
    @param phi: 
    @param etakf: dimensionless span coordinate [-]
    """
    tk = calctk(phiLE, py2_div(span, 2.0), etakf, py2_div(Sref, 2.0))
    ti = calcti(tk, etakf, phiLE, py2_div(span, 2.0))
    etaD = calcetaD(phiLE, tk, py2_div(span, 2.0))
    ta = tk
    return (ti, tk, ta, etaD)

def calctk(phiLE, span, etakf, Sref):
    phi = phiLE * rad
    t1 = py2_div(2 * sqrt(sin(phi)), cos(phi))
    t2 = sqrt(py2_pow(span, 2) * (py2_pow(etakf, 2) + 1) * sin(phi) - cos(phi) * Sref)
    t3 = 2 * span * tan(phi)
    return t3 - t1 * t2

def calcti(tk, etakf, phiLE, span):
    phi = phiLE * rad
    return tk + py2_div(2 * etakf * span, tan(py2_div(pi, 2) - phi))

def calcetaD(phiLE, tk, span):
    phi = phiLE * rad
    return py2_div(tan(py2_div(pi, 2) - phi) * tk, 2 * span)
