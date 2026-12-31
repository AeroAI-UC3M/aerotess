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
from ..Aircraft.Parameter.uID import uID
from .Aileron.aileron import aileron
from .Geometry.location import location
from .Slat.slat import slat
from .Flap.flap import flap
from .Spoiler.spoiler import spoiler
from .Aerodynamic.cD0c import cD0c
from .Aerodynamic.cDMINoffset import cDMINoffset
from .Aerodynamic.cDw import cDw
from .Aerodynamic.cLMAX import cLMAX
from .Aerodynamic.cLalpha import cLalpha
from .Aerodynamic.cfLAM import cfLAM
from .Aerodynamic.cfTURB import cfTURB
from .Aerodynamic.cM0CR import cM0CR
from .Aerodynamic.formFactor import formFactor
from .Aerodynamic.machCrit import machCrit
from .Aerodynamic.machDD import machDD
from .Aerodynamic.nLam import nLam
from .Aerodynamic.oswald import oswald
from .Aerodynamic.reynoldsNr import reynoldsNr
from .CPACS.cFuselage import cFuselage
from .CPACS.cKink import cKink
from .CPACS.xFuselage import xFuselage
from .CPACS.xKink import xKink
from .CPACS.xTip import xTip
from .CPACS.yFuselage import yFuselage
from .CPACS.yKink import yKink
from .CPACS.zFuselage import zFuselage
from .CPACS.zKink import zKink
from .CPACS.zTip import zTip
from .CoG.posCoG import posCoG
from .Geometry.LoD import LoD
from .Geometry.aspectRatio import aspectRatio
from .Geometry.cMAC import cMAC
from .Geometry.cRoot import cRoot
from .Geometry.cTip import cTip
from .Geometry.dihedral import dihedral
from .Geometry.etaKink import etaKink
from .Geometry.expArea import expArea
from .Geometry.phi25 import phi25
from .Geometry.phi50 import phi50
from .Geometry.phiLE import phiLE
from .Geometry.phiTE import phiTE
from .Geometry.refArea import refArea
from .Geometry.span import span
from .Geometry.taperRatio import taperRatio
from .Geometry.tcAVG import tcAVG
from .Geometry.twist import twist
from .Geometry.wetArea import wetArea
from .Geometry.xMAC import xMAC
from .Geometry.xMAC25 import xMAC25
from .Geometry.xRoot import xRoot
from .Geometry.yMAC import yMAC
from .Geometry.zRoot import zRoot
from .Mass.mWing import mWing
from aerotess.corrected.Handler.Component import component
from aerotess.corrected.Handler.Parameter import parameter
from .Geometry.etaEngine import etaEngine
from aerotess.corrected.Lib.CPACS.Export.enums import WING_LOD
from .Aerodynamic.cM0TO import cM0TO
from .Aerodynamic.cM0L import cM0L

class wing(component):
    """
    class for the description of the wing
    inherits component for throwing errors
    Component Class
    """

    def __init__(self, aircraft, parent=None):
        """
        will initialize instance mainly used for documentation
        links to the aircraft instance
        initiates the airfoil class
        @Method: Component Constructor
        """
        if parent is None:
            parent = aircraft
        component.__init__(self, parent)
        self.id = 'wing'
        self.aircraft = aircraft
        self.level = 2
        self.UID = uID(parent=self, cpacsPath='/cpacs/toolspecific/aerotess/wingUID')
        self.mWing = mWing(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mWingsStructure/mWingStructure[1]/massDescription[' + self.id + '_mass]/mass')
        self.parentUID = parameter(parent=self, value=self.id, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mWingsStructure/mWingStructure[1]/massDescription[' + self.id + '_mass]/parentUID')
        self.posCoG = posCoG(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mWingsStructure/mWingStructure[1]/massDescription[' + self.id + '_mass]/location/x')
        self.location = location(parent=self)
        self.refArea = refArea(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/reference/area')
        self.expArea = expArea(parent=self)
        self.wetArea = wetArea(parent=self)
        self.aspectRatio = aspectRatio(parent=self)
        self.span = span(parent=self)
        self.taperRatio = taperRatio(parent=self)
        self.tcAVG = tcAVG(parent=self)
        self.cRoot = cRoot(parent=self)
        self.cTip = cTip(parent=self)
        self.cMAC = cMAC(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/reference/length')
        self.yMAC = yMAC(parent=self)
        self.xMAC = xMAC(parent=self)
        self.xMAC25 = xMAC25(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/reference/point/x')
        self.phiLE = phiLE(parent=self)
        self.phiTE = phiTE(parent=self)
        self.phi25 = phi25(parent=self)
        self.phi50 = phi50(parent=self)
        self.dihedral = dihedral(parent=self)
        self.twist = twist(parent=self)
        self.xRoot = xRoot(parent=self)
        self.zRoot = zRoot(parent=self)
        self.LoD = LoD(parent=self)
        self.etaKink = etaKink(parent=self)
        self.etaEngine = etaEngine(parent=self)
        self.cLalpha = cLalpha(parent=self)
        self.cLMAX = cLMAX(parent=self)
        self.formFactor = formFactor(parent=self)
        self.reynoldsNr = reynoldsNr(parent=self)
        self.cfLAM = cfLAM(parent=self)
        self.cfTURB = cfTURB(parent=self)
        self.cD0c = cD0c(parent=self)
        self.oswald = oswald(parent=self)
        self.cDMINoffset = cDMINoffset(parent=self)
        self.nLam = nLam(parent=self)
        self.cDw = cDw(parent=self)
        self.machDD = machDD(parent=self)
        self.machCrit = machCrit(parent=self)
        self.cM0CR = cM0CR(parent=self)
        self.cM0TO = cM0TO(parent=self)
        self.cM0L = cM0L(parent=self)
        self.airfoilr = airfoil(self, position='root')
        self.airfoilt = airfoil(self, position='tip')
        self.aileron = aileron(self)
        self.slat = slat(self)
        self.flap = flap(self)
        self.spoiler = spoiler(self)
        self.xFuselage = xFuselage(parent=self)
        self.yFuselage = yFuselage(parent=self)
        self.zFuselage = zFuselage(parent=self)
        self.cFuselage = cFuselage(parent=self)
        self.xKink = xKink(parent=self)
        self.yKink = yKink(parent=self)
        self.zKink = zKink(parent=self)
        self.cKink = cKink(parent=self)
        self.xTip = xTip(parent=self)
        self.zTip = zTip(parent=self)

    def cpacsExport(self, CPACSObj):
        """
        this methods exports all parameters nested in the component. Nested Components will be called as well.
        cpacsPath must be filled
        @author: Jonas Jepsen
        @param CPACSObj: the CPACS object holding the data for export
        """
        from aerotess.corrected.Lib.CPACS.Export.Wing.Shape.functions import createWingAirfoil
        from aerotess.corrected.Lib.CPACS.Export.Wing.wing import createWing
        if self.aircraft.strut.active.getValue():
            self.LoD.setValueCalc(WING_LOD.SBW)
        try:
            etaKink = self.etaKink.getValue()
            etaEngine = self.aircraft.engine.yEngine.getValue() / self.span.getValue() * 2.0
            createWingAirfoil(CPACSObj)
            createWing(CPACSObj, id=self.id, zeroWing=self, LoD=self.LoD.getValue())
        except (ZeroDivisionError, _software.ExportSkip) as e:
            self.log.warning('AeroTESS EXPORT: WING could not be created due to "%s"!', e)
        super(wing, self).cpacsExport(CPACSObj)
import aerotess.corrected._software as _software
