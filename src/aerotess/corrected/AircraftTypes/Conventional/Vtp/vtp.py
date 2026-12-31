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
from aerotess.corrected._py3exp_compat import py2_mod
from ..Airfoil.airfoil import airfoil
from ..Aircraft.Parameter.uID import uID
from .Rudder.rudder import rudder
from .CoG.posCoG import posCoG
from .Geometry.LoD import LoD
from .Geometry.aspectRatio import aspectRatio
from .Geometry.cVT import cVT
from .Geometry.expArea import expArea
from .Geometry.lVT import lVT
from .Geometry.phi25 import phi25
from .Geometry.phi50 import phi50
from .Geometry.phiTE import phiTE
from .Geometry.refArea import refArea
from .Geometry.refAreaTakeOff import refAreaTakeOff
from .Geometry.refAreaLanding import refAreaLanding
from .Geometry.span import span
from .Geometry.taperRatio import taperRatio
from .Geometry.xMAC import xMAC
from .Geometry.xRoot import xRoot
from .Geometry.zRoot import zRoot
from .Mass.mVtp import mVtp
from ..Wing.Aerodynamic.cD0c import cD0c
from ..Wing.Aerodynamic.cLMAX import cLMAX
from ..Wing.Aerodynamic.cLalpha import cLalpha
from ..Wing.Aerodynamic.cfLAM import cfLAM
from ..Wing.Aerodynamic.cfTURB import cfTURB
from ..Wing.Aerodynamic.formFactor import formFactor
from ..Wing.Aerodynamic.reynoldsNr import reynoldsNr
from ..Wing.Geometry.cMAC import cMAC
from .Geometry.cRoot import cRoot
from ..Wing.Geometry.cTip import cTip
from .Geometry.phiLE import phiLE
from ..Wing.Geometry.tcAVG import tcAVG
from ..Wing.Geometry.wetArea import wetArea
from ..Wing.Geometry.yMAC import yMAC
from ..Wing.wing import wing
from aerotess.corrected.Handler.Component import component
from aerotess.corrected.Handler.Parameter import parameter
from ..Wing.Aerodynamic.nLam import nLam

class vtp(wing):
    """
    Class for the vertical tailplane it inherits the wing class 
    """

    def __init__(self, aircraft, parent=None):
        """
        will initialize instance mainly used for documentation
        links to the aircraft instance
        initiates the airfoil class
        @Method: Component Constructor
        """
        component.__init__(self, parent)
        self.id = 'vtp'
        self.aircraft = aircraft
        self.level = 2
        self.UID = uID(parent=self, cpacsPath='/cpacs/toolspecific/aerotess/vtpUID')
        self.mVtp = mVtp(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mWingsStructure/mWingStructure[3]/massDescription[' + self.id + '_mass]/mass')
        self.parentUID = parameter(parent=self, value=self.id, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mWingsStructure/mWingStructure[3]/massDescription[' + self.id + '_mass]/parentUID')
        self.posCoG = posCoG(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mWingsStructure/mWingStructure[3]/massDescription[' + self.id + '_mass]/location/x')
        self.refArea = refArea(parent=self)
        self.refAreaTakeOff = refAreaTakeOff(parent=self)
        self.refAreaLanding = refAreaLanding(parent=self)
        self.expArea = expArea(parent=self)
        self.wetArea = wetArea(parent=self)
        self.aspectRatio = aspectRatio(parent=self)
        self.span = span(parent=self)
        self.taperRatio = taperRatio(parent=self)
        self.tcAVG = tcAVG(parent=self)
        self.cRoot = cRoot(parent=self)
        self.cTip = cTip(parent=self)
        self.cMAC = cMAC(parent=self)
        self.yMAC = yMAC(parent=self)
        self.xMAC = xMAC(parent=self)
        self.phiLE = phiLE(parent=self)
        self.phiTE = phiTE(parent=self)
        self.phi25 = phi25(parent=self)
        self.phi50 = phi50(parent=self)
        self.xRoot = xRoot(parent=self)
        self.zRoot = zRoot(parent=self)
        self.lVT = lVT(parent=self)
        self.cVT = cVT(parent=self)
        self.LoD = LoD(parent=self)
        self.cLalpha = cLalpha(parent=self)
        self.cLMAX = cLMAX(parent=self)
        self.formFactor = formFactor(parent=self)
        self.reynoldsNr = reynoldsNr(parent=self)
        self.cfLAM = cfLAM(parent=self)
        self.cfTURB = cfTURB(parent=self)
        self.cD0c = cD0c(parent=self)
        self.nLam = nLam(parent=self)
        self.airfoilr = airfoil(self, parent=self)
        self.airfoilt = airfoil(self, parent=self)
        self.rudder = rudder(self)

    def cpacsExport(self, CPACSObj):
        """
        this methods exports all parameters nested in the component. Nested Components will be called as well. 
        cpacsPath must be filled
        @author: Jonas Jepsen
        @param CPACSObj: the CPACS object holding the data for export
        """
        from aerotess.corrected.Lib.CPACS.Export.VTP.vtp import createVTP
        _software.require('D30', _software.tail_level_supported(self), py2_mod('export level of detail %s is not supported for the VTP %s (only 0 and 1); the element is skipped', (dict.get(self.LoD, 'value'), self.id)), element=py2_mod('VTP %s', self.id))
        createVTP(CPACSObj, self.id, self.xRoot.getValue(), self.zRoot.getValue(), self.airfoilr.tc.getValue(), self.airfoilt.tc.getValue(), self.cRoot.getValue(), self.cTip.getValue(), self.span.getValue(), self.phiLE.getValue(), self.LoD.getValue())
        super(wing, self).cpacsExport(CPACSObj)
import aerotess.corrected._software as _software
