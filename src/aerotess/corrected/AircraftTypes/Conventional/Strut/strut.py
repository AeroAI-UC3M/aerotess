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
from ..Airfoil.airfoil import airfoil
from .Geometry.active import active
from .Geometry.depth import depth
from .Geometry.etaStrut import etaStrut
from .Mass.mStrut import mStrut
from .Aerodynamic.cD0c import cD0c
from ..Wing.Aerodynamic.cfLAM import cfLAM
from ..Wing.Aerodynamic.cfTURB import cfTURB
from ..Wing.Aerodynamic.formFactor import formFactor
from ..Wing.Aerodynamic.nLam import nLam
from ..Wing.Aerodynamic.reynoldsNr import reynoldsNr
from .Geometry.xTip import xTip
from .Geometry.yTip import yTip
from .Geometry.zTip import zTip
from .Geometry.xRoot import xRoot
from .Geometry.yRoot import yRoot
from .Geometry.zRoot import zRoot
from .Geometry.aspectRatio import aspectRatio
from ..Wing.Geometry.cMAC import cMAC
from .Geometry.cRoot import cRoot
from ..Wing.Geometry.cTip import cTip
from .Geometry.dihedral import dihedral
from ..Wing.Geometry.expArea import expArea
from .Geometry.phi25 import phi25
from .Geometry.phi50 import phi50
from .Geometry.phiLE import phiLE
from .Geometry.phiTE import phiTE
from .Geometry.refArea import refArea
from .Geometry.span import span
from .Geometry.taperRatio import taperRatio
from ..Wing.Geometry.tcAVG import tcAVG
from .Geometry.twist import twist
from ..Wing.Geometry.wetArea import wetArea
from ..Wing.Geometry.xMAC import xMAC
from ..Wing.Geometry.xMAC25 import xMAC25
from ..Wing.Geometry.yMAC import yMAC
from ..Wing.wing import wing
from aerotess.corrected.Handler.Component import component
from aerotess.corrected.Lib.CPACS.Export.enums import WING_LOD
from aerotess.corrected.Handler.Parameter import parameter

class strut(wing):
    """
    class for the description of the strut as it would be included in a strut-braced wing design
    inherits component to throw errors and methods
    Component Class
    """

    def __init__(self, aircraft, parent=None):
        """
        will initialize instance mainly used for documentation
        links to the aircraft instance
        initiates the airfoil class
        @Method: Component Constructor
        """
        component.__init__(self, parent)
        self.id = 'strut'
        self.aircraft = aircraft
        self.level = 2
        self.mStrut = mStrut(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mWingsStructure/mWingStructure[4]/massDescription[' + self.id + '_mass]/mass')
        self.parentUID = parameter(parent=self, value=self.id, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mWingsStructure/mWingStructure[4]/massDescription[' + self.id + '_mass]/parentUID')
        self.refArea = refArea(parent=self)
        self.expArea = expArea(parent=self)
        self.wetArea = wetArea(parent=self)
        self.aspectRatio = aspectRatio(parent=self)
        self.span = span(parent=self)
        self.depth = depth(parent=self)
        self.active = active(parent=self)
        self.taperRatio = taperRatio(parent=self)
        self.tcAVG = tcAVG(parent=self)
        self.cRoot = cRoot(parent=self)
        self.cTip = cTip(parent=self)
        self.cMAC = cMAC(parent=self)
        self.yMAC = yMAC(parent=self)
        self.xMAC = xMAC(parent=self)
        self.xMAC25 = xMAC25(parent=self)
        self.phiLE = phiLE(parent=self)
        self.phiTE = phiTE(parent=self)
        self.phi25 = phi25(parent=self)
        self.phi50 = phi50(parent=self)
        self.dihedral = dihedral(parent=self)
        self.twist = twist(parent=self)
        self.etaStrut = etaStrut(parent=self)
        self.xRoot = xRoot(parent=self)
        self.yRoot = yRoot(parent=self)
        self.zRoot = zRoot(parent=self)
        self.xTip = xTip(parent=self)
        self.yTip = yTip(parent=self)
        self.zTip = zTip(parent=self)
        self.formFactor = formFactor(parent=self)
        self.reynoldsNr = reynoldsNr(parent=self)
        self.cfLAM = cfLAM(parent=self)
        self.cfTURB = cfTURB(parent=self)
        self.cD0c = cD0c(parent=self)
        self.nLam = nLam(parent=self)
        self.airfoilr = airfoil(self, position='root', parent=self)
        self.airfoilt = airfoil(self, position='tip', parent=self)

    def cpacsExport(self, CPACSObj):
        """
        this methods exports all parameters nested in the component. Nested Components will be called as well.
        cpacsPath must be filled
        @author: Jonas Jepsen
        @param CPACSObj: the CPACS object holding the data for export
        """
        from aerotess.corrected.Lib.CPACS.Export.Wing.wing import createWing
        if self.active.getValue():
            createWing(CPACSObj, id=self.id, zeroWing=self, LoD=WING_LOD.STRUT)
            super(wing, self).cpacsExport(CPACSObj)
