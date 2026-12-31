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
from .Mass.mPylon import mPylon
from aerotess.corrected.Handler.Component import component

class pylon(component):
    """
    Pylon Class
    """

    def __init__(self, aircraft, parent=None):
        """
        @Method: Component Constructor
        """
        if parent is None:
            parent = aircraft
        component.__init__(self, parent)
        self.id = 'pylon'
        self.aircraft = aircraft
        self.level = 2
        self.mPylon = mPylon(parent=self)

    def cpacsExport(self, CPACSObj):
        """
        Export routine for the pylon
        """
        from aerotess.corrected.Lib.CPACS.Export.export import getObjfromXpath
        from aerotess.corrected.Lib.CPACS.cpacs import doubleBaseType, genericMassType, stringUIDBaseType
        cpacsPath = '/cpacs/vehicles/aircraft/model/enginePylons/enginePylon'
        _software.require('D28', not (_software.wing_is_skipped(self.aircraft.wing) and dict.get(self.aircraft.engine.location, 'value')), 'the pylon is attached to the wing, which is not exported; the element is skipped', element='enginePylon')
        myPylon = getObjfromXpath(CPACSObj, cpacsPath)
        myPylon.set_uID('enginePylon')
        if self.aircraft.engine.location.getValue():
            myPylon.set_parentUID(stringUIDBaseType(valueOf_='wing'))
        else:
            myPylon.set_parentUID(stringUIDBaseType(valueOf_='fuselage'))
        mass = doubleBaseType(valueOf_=py2_str(self.mPylon.getValue()))
        cpacsPath = '/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mStructure/mPylons'
        mPylons = getObjfromXpath(CPACSObj, cpacsPath)
        massDescription = genericMassType(uID='pylon_mass', mass=mass, parentUID=stringUIDBaseType(valueOf_='enginePylon'))
        mPylons.set_massDescription(massDescription)
        super(pylon, self).cpacsExport(CPACSObj)
import aerotess.corrected._software as _software
