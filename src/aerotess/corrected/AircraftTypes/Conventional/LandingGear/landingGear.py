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
from .Mass.mLandingGear import mLandingGear
from .Mass.mNoseGear import mNoseGear
from .Position.eta import eta
from .Position.xsi import xsi
from .Position.xLandingGear import xLandingGear
from .Position.yLandingGear import yLandingGear
from .Position.yNoseGear import yNoseGear
from .Position.zLandingGear import zLandingGear
from .Position.xNoseGear import xNoseGear
from .Position.zNoseGear import zNoseGear
from aerotess.corrected.Handler.Component import component
from .Aerodynamic.dCDextendedLG import dCDextendedLG

class landingGear(component):
    """
    Landing Gear Class
    """

    def __init__(self, aircraft, parent=None):
        """
        @Method: Component Constructor
        """
        component.__init__(self, parent)
        self.id = 'landingGear'
        self.aircraft = aircraft
        self.level = 2
        self.mLandingGear = mLandingGear(parent=self)
        self.mNoseGear = mNoseGear(parent=self)
        self.eta = eta(parent=self)
        self.xsi = xsi(parent=self)
        self.xLandingGear = xLandingGear(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/landingGear/mainGears/mainGear/fuselageAttachment/translation/x')
        self.yLandingGear = yLandingGear(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/landingGear/mainGears/mainGear/fuselageAttachment/translation/y')
        self.zLandingGear = zLandingGear(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/landingGear/mainGears/mainGear/fuselageAttachment/translation/z')
        self.xNoseGear = xNoseGear(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/landingGear/noseGears/noseGear/fuselageAttachment/translation/x')
        self.yNoseGear = yNoseGear(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/landingGear/noseGears/noseGear/fuselageAttachment/translation/y')
        self.zNoseGear = zNoseGear(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/landingGear/noseGears/noseGear/fuselageAttachment/translation/z')
        self.dCDextendedLG = dCDextendedLG(parent=self)

    def cpacsExport(self, CPACSObj):
        """
        Export routine for the main and nose landing gear
        """
        from aerotess.corrected.Lib.CPACS.Export.export import getObjfromXpath
        from aerotess.corrected.Lib.CPACS.cpacs import doubleBaseType, genericMassType, mLandingGearType, stringUIDBaseType
        cpacsPath = '/cpacs/vehicles/aircraft/model/landingGear/mainGears/mainGear'
        myMainGear = getObjfromXpath(CPACSObj, cpacsPath)
        myMainGear.set_parentUID(stringUIDBaseType(valueOf_='fuselage'))
        myMainGear.set_uID('mainGear')
        myMainGear.set_symmetry('x-z-plane')
        mass = doubleBaseType(valueOf_=py2_str(self.mLandingGear.getValue()))
        cpacsPath = '/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mLandingGears'
        myLandingGears = getObjfromXpath(CPACSObj, cpacsPath)
        massDescription = genericMassType(uID='mainGear_Mass', mass=mass, parentUID=stringUIDBaseType(valueOf_='mainGear'))
        myRightMainGear = mLandingGearType(massDescription=massDescription)
        myLandingGears.add_mLandingGear(myRightMainGear)
        cpacsPath = '/cpacs/vehicles/aircraft/model/landingGear/noseGears/noseGear'
        myNoseGear = getObjfromXpath(CPACSObj, cpacsPath)
        myNoseGear.set_parentUID(stringUIDBaseType(valueOf_='fuselage'))
        myNoseGear.set_uID('noseGear')
        mass = doubleBaseType(valueOf_=py2_str(self.mNoseGear.getValue()))
        cpacsPath = '/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mLandingGears'
        myLandingGears = getObjfromXpath(CPACSObj, cpacsPath)
        massDescription = genericMassType(uID='noseGear_mass', mass=mass, parentUID=stringUIDBaseType(valueOf_='noseGear'))
        myRightMainGear = mLandingGearType(massDescription=massDescription)
        myLandingGears.add_mLandingGear(myRightMainGear)
        super(landingGear, self).cpacsExport(CPACSObj)
