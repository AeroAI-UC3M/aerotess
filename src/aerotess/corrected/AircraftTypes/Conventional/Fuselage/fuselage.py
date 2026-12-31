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
from .Aerodynamic.cD0c import cD0c
from .Aerodynamic.cfLAM import cfLAM
from .Aerodynamic.cfTURB import cfTURB
from .Aerodynamic.dragArea import dragArea
from .Aerodynamic.formFactor import formFactor
from .Aerodynamic.nLam import nLam
from .Aerodynamic.reynoldsNr import reynoldsNr
from .Cabin.cargoDeck import cargoDeck
from .Cabin.nAisle import nAisle
from .Cabin.nClasses import nClasses
from .Cabin.nPaxR import nPaxR
from .Cabin.nRow import nRow
from .Cabin.refAbreast import refAbreast
from .Cabin.refLayout import refLayout
from .CoG.posCoG import posCoG
from .Geometry.xRoot import xRoot
from .Geometry.LoD import LoD
from .Geometry.dfus import dfus
from .Geometry.lcabin import lcabin
from .Geometry.lcockpit import lcockpit
from .Geometry.lfus import lfus
from .Geometry.lnose import lnose
from .Geometry.loverlay import loverlay
from .Geometry.ltail import ltail
from .Geometry.wetArea import wetArea
from .Mass.mFurn import mFurn
from .Mass.mFuselage import mFuselage
from .Mass.mStructure import mStructure
from aerotess.corrected.Handler.Component import component
from .Cabin.paxDensity import paxDensity
from .Cabin.yFloor import yFloor
from .Cabin.zFloor import zFloor
from .Cabin.vcabin import vcabin
from .Cabin.hcabin import hcabin
from .Cabin.dcabin import dcabin

class fuselage(component):
    """
    fuselage Class
    """

    def __init__(self, aircraft, parent=None):
        """
        initializes fuselage object
        mostly used for documentation
        establishes link to the aircraft class
        @Method: Component Constructor
        """
        component.__init__(self, parent)
        self.id = 'fuselage'
        self.aircraft = aircraft
        self.level = 2
        self.mFuselage = mFuselage(parent=self)
        self.mFurn = mFurn(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mFurnishing/massDescription/mass')
        self.mStructure = mStructure(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mFuselagesStructure/mFuselageStructure/massDescription/mass')
        self.posCoG = posCoG(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mFuselagesStructure/mFuselageStructure/massDescription/location/x')
        self.xRoot = xRoot(parent=self)
        self.dfus = dfus(parent=self)
        self.lfus = lfus(parent=self)
        self.lcabin = lcabin(parent=self)
        self.lcockpit = lcockpit(parent=self)
        self.lnose = lnose(parent=self)
        self.ltail = ltail(parent=self)
        self.loverlay = loverlay(parent=self)
        self.wetArea = wetArea(parent=self)
        self.LoD = LoD(parent=self)
        self.nRow = nRow(parent=self)
        self.nPaxR = nPaxR(parent=self)
        self.nAisle = nAisle(parent=self)
        self.nClasses = nClasses(parent=self)
        self.refLayout = refLayout(parent=self)
        self.refAbreast = refAbreast(parent=self)
        self.cargoDeck = cargoDeck(parent=self)
        self.paxDensity = paxDensity(parent=self)
        self.dcabin = dcabin(parent=self)
        self.hcabin = hcabin(parent=self)
        self.vcabin = vcabin(parent=self)
        self.yFloor = yFloor(parent=self)
        self.zFloor = zFloor(parent=self)
        self.formFactor = formFactor(parent=self)
        self.reynoldsNr = reynoldsNr(parent=self)
        self.cfLAM = cfLAM(parent=self)
        self.cfTURB = cfTURB(parent=self)
        self.cD0c = cD0c(parent=self)
        self.dragArea = dragArea(parent=self)
        self.nLam = nLam(parent=self)
        _physics.fuselage_inputs(self)

    def cpacsExport(self, CPACSObj):
        """
        this methods exports all parameters nested in the component. Nested Components will be called as well. 
        cpacsPath must be filled
        """
        from aerotess.corrected.Lib.CPACS.Export.Fuselage.fuselage import createFuselageProfile, createFuselage
        self.log.debug(py2_mod('lfus,lcabin,lcockpit,lnose,ltail,loverlay: %s, %s, %s, %s, %s, %s', (self.lfus.getValue(), self.lcabin.getValue(), self.lcockpit.getValue(), self.lnose.getValue(), self.ltail.getValue(), self.loverlay.getValue())))
        createFuselageProfile(CPACSObj, 'Circle')
        createFuselage(CPACSObj, self.id, self.dfus.getValue(), self.lnose.getValue(), self.lfus.getValue() - self.ltail.getValue() - self.lnose.getValue(), self.ltail.getValue(), self.LoD.getValue())
        super(fuselage, self).cpacsExport(CPACSObj)
import aerotess.corrected._physics as _physics
