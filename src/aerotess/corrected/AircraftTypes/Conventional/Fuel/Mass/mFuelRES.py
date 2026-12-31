#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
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
'''
# Modified by the AeroTESS project (UC3M): Python 3 and corrections, see src/aerotess/corrected/MODIFICATIONS.md
from cmath import pi, cos, sin, exp

from aerotess.corrected.Handler.Parameter import parameter

rad = pi / 180.


class mFuelRES(parameter):
    '''
    The fuel used in the reserve segment

    :Unit: [kg]
    '''

    def __init__(self, value=0., unit='kg', parent='', cpacsPath=''):
        super(mFuelRES, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent,
                                       cpacsPath=cpacsPath)

    def calc(self):
        '''
        Calculates the fuel mass used in the reserve segment. This is a simplified approach to the reserve fuel mass needed.
        It takes into account a climb from FL15 (1500ft) to cruise altitude and a cruise to alternate for 200nm

        :Source: adapted from DLR-LY-IL Performance Tool, J. Fuchte, 2011
        :Source: Getting to Grips with Aircraft Performance, N.N., Airbus, 2002, pp. 174

        .. todo::

           Currently there is no holding implemented in this method
        '''
        #===============================================================================
        #Getting Values from Parameters
        #===============================================================================
        #@note: Set Cruise Distance to Alternate to 200nm
        distALT = 370000.

        mFuelCLIMB = self.parent.aircraft.fuel.mFuelCLIMB.getValue()
        mFuelCR = self.parent.aircraft.fuel.mFuelCR.getValue()
        mFuelTO = self.parent.aircraft.fuel.mFuelTO.getValue()
        mFuelDESCENT = self.parent.aircraft.fuel.mFuelDESCENT.getValue()
        mFM = self.parent.aircraft.fuel.mFM.getValue()
        
        #get Engine Data
        sfcCR = self.parent.aircraft.engine.sfcCR.getValue()

        #get Atmosphere Data
        q = self.parent.aircraft.atmosphere.qFL160.getValue()
        rhoT = self.parent.aircraft.atmosphere.rhoFL160.getValue()
        rhoB = self.parent.aircraft.atmosphere.rhoFL15.getValue()

        #get Aero Data
        cD0 = self.parent.aircraft.cD0.getValue()
        oswald = self.parent.aircraft.oswald.getValue()
        cDMINoffset = self.parent.aircraft.wing.cDMINoffset.getValue()

        #get Wing Data
        refArea = self.parent.aircraft.wing.refArea.getValue()
        aspectRatio = self.parent.aircraft.wing.aspectRatio.getValue()

        #get Mass Data
        oEM = self.parent.aircraft.oEM.getValue()
        mPayload = self.parent.aircraft.payload.mPayload.getValue()

        #=======================================================================
        # Climb Segment
        #=======================================================================

        tasT = self.parent.aircraft.atmosphere.TASFL160.getValue()
        
        mFuelClimbAlternate = self.parent.aircraft.fuel.mFuelCLIMBAlternate.getValue()
        
        #=======================================================================
        # Cruise to alternate
        #=======================================================================

        mFuelCRAlternate = self.parent.aircraft.fuel.mFuelALT.getValue()

        #=======================================================================
        # Loiter
        #=======================================================================

        mFuelLoiter = self.parent.aircraft.fuel.mFuelLOI.getValue()

        mFuel = _physics.with_contingency(self, mFuelClimbAlternate + mFuelCRAlternate + mFuelLoiter, mFuelLoiter, mFM)
        if mFuel < 0.:
            self.log.warning('AeroTESS FUEL: Calculated %s is negative and will be reset to zero!' % self.longName)
            mFuel = 0.
        return _physics.bounded_fuel(self, mFuel)
import aerotess.corrected._physics as _physics
