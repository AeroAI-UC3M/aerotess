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
from cmath import tan, pi
from ..Airfoil.airfoil import airfoil
from .Aerodynamic.detadalpha import detadalpha
from .Aerodynamic.cLMAXht import cLMAXht
from .Aerodynamic.DPR import DPR
from .Aerodynamic.CLalphaHTP_TO import CLalphaHTP_TO
from .Aerodynamic.CLalphaHTP_CR import CLalphaHTP_CR
from .Aerodynamic.CLalphaHTP_L import CLalphaHTP_L
from .CoG.posCoG import posCoG
from .Geometry.LoD import LoD
from .Geometry.aspectRatio import aspectRatio
from .Geometry.cHT import cHT
from .Geometry.lHT import lHT
from .Geometry.location import location
from .Geometry.phi25 import phi25
from .Geometry.phi50 import phi50
from .Geometry.refArea import refArea
from .Geometry.refAreaTakeOff import refAreaTakeOff
from .Geometry.refAreaCruise import refAreaCruise
from .Geometry.refAreaLanding import refAreaLanding
from .Geometry.span import span
from .Geometry.taperRatio import taperRatio
from .Geometry.xMAC import xMAC
from .Geometry.xRoot import xRoot
from .Geometry.zRoot import zRoot
from .Mass.mHtp import mHtp
from ..Aircraft.Parameter.uID import uID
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
from ..Wing.Geometry.dihedral import dihedral
from .Geometry.expArea import expArea
from ..Wing.Geometry.phiLE import phiLE
from ..Wing.Geometry.phiTE import phiTE
from ..Wing.Geometry.tcAVG import tcAVG
from ..Wing.Geometry.wetArea import wetArea
from ..Wing.Geometry.yMAC import yMAC
from ..Wing.Geometry.xMAC25 import xMAC25
from ..Wing.wing import wing
from aerotess.corrected.Handler.Component import component
from aerotess.corrected.Handler.Parameter import parameter
from ..Wing.Aerodynamic.nLam import nLam
from .Elevator.elevator import elevator

class htp(wing):
    """
    The horizontal tailplane it inherits the wing class
    
    Several parameters are inherited from the wing as well!!!
    """

    def __init__(self, aircraft, parent=None):
        """
        will initialize instance mainly used for documentation
        links to the aircraft instance
        initiates the airfoil class
        """
        component.__init__(self, parent)
        self.id = 'htp'
        self.aircraft = aircraft
        self.level = 2
        self.UID = uID(parent=self, cpacsPath='/cpacs/toolspecific/aerotess/htpUID')
        self.mHtp = mHtp(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mWingsStructure/mWingStructure[2]/massDescription[' + self.id + '_mass]/mass')
        self.parentUID = parameter(parent=self, value=self.id, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mWingsStructure/mWingStructure[2]/massDescription[' + self.id + '_mass]/parentUID')
        self.posCoG = posCoG(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mWingsStructure/mWingStructure[2]/massDescription[' + self.id + '_mass]/location/x')
        self.refArea = refArea(parent=self)
        self.refAreaTakeOff = refAreaTakeOff(parent=self)
        self.refAreaCruise = refAreaCruise(parent=self)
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
        self.xMAC25 = xMAC25(parent=self)
        self.phiLE = phiLE(parent=self)
        self.phiTE = phiTE(parent=self)
        self.phi25 = phi25(parent=self)
        self.phi50 = phi50(parent=self)
        self.xRoot = xRoot(parent=self)
        self.zRoot = zRoot(parent=self)
        self.lHT = lHT(parent=self)
        self.cHT = cHT(parent=self)
        self.dihedral = dihedral(parent=self)
        self.LoD = LoD(parent=self)
        self.location = location(parent=self)
        self.cLalpha = cLalpha(parent=self)
        self.cLMAX = cLMAX(parent=self)
        self.cLMAXht = cLMAXht(parent=self)
        self.CLalphaHTP_TO = CLalphaHTP_TO(parent=self)
        self.CLalphaHTP_CR = CLalphaHTP_CR(parent=self)
        self.CLalphaHTP_L = CLalphaHTP_L(parent=self)
        self.formFactor = formFactor(parent=self)
        self.reynoldsNr = reynoldsNr(parent=self)
        self.cfLAM = cfLAM(parent=self)
        self.cfTURB = cfTURB(parent=self)
        self.cD0c = cD0c(parent=self)
        self.nLam = nLam(parent=self)
        self.detadalpha = detadalpha(parent=self)
        self.DPR = DPR(parent=self)
        self.airfoilr = airfoil(self, parent=self)
        self.airfoilt = airfoil(self, parent=self)
        self.elevator = elevator(self, parent=self)

    def cpacsExport(self, CPACSObj):
        """
        this methods exports all parameters nested in the component. Nested Components will be called as well. 
        cpacsPath must be filled
        
        :Author: Jonas Jepsen
        :param CPACSObj: the CPACS object holding the data for export
        """
        from aerotess.corrected.Lib.CPACS.Export.HTP.htp import createHTP
        xRoot = self.xRoot.getValue()
        zRoot = self.zRoot.getValue()
        _software.require('D30', _software.tail_level_supported(self), py2_mod('export level of detail %s is not supported for the HTP %s (only 0 and 1); the element is skipped', (dict.get(self.LoD, 'value'), self.id)), element=py2_mod('HTP %s', self.id))
        createHTP(CPACSObj, self.id, xRoot, zRoot, self.airfoilr.tc.getValue(), self.airfoilt.tc.getValue(), self.cRoot.getValue(), self.cTip.getValue(), self.span.getValue(), self.phiLE.getValue(), self.dihedral.getValue(), self.LoD.getValue(), self.location.getValue())
        super(wing, self).cpacsExport(CPACSObj)
import aerotess.corrected._software as _software
