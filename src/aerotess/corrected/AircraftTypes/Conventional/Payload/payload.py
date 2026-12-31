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
from .Mass.mCargo import mCargo
from .Mass.mPax import mPax
from .Mass.mPayload import mPayload
from .Mass.mSinglePax import mSinglePax
from .Mass.paxSeats import paxSeats
from .Mass.posCoG import posCoG
from aerotess.corrected.Handler.Component import component


class payload(component):
    '''
    Payload Class
    '''

    def __init__(self, aircraft, parent=None):
        '''
        @Method: Component Constructor
        '''
        component.__init__(self, parent)
        self.id = 'payload'
        self.aircraft = aircraft
        self.level = 2

        #Mass
        self.mPayload = mPayload(parent=self,
            cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/payload/massDescription/mass')
        self.mCargo = mCargo(parent=self,
            cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/payload/mCargo/massDescription/mass')
        self.paxSeats = paxSeats(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/global/paxSeats')
        self.mPax = mPax(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/payload/mPax/massDescription/mass')
        self.mSinglePax = mSinglePax(parent=self)
        #Cog
        self.posCoG = posCoG(parent=self)

        ###################################################################################################
        #EOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFE#
        ###################################################################################################
