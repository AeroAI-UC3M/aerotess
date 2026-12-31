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

from .Mass.mFM import mFM
from .Mass.mFuelCLIMB import mFuelCLIMB
from .Mass.mFuelCR import mFuelCR
from .Mass.mFuelDESCENT import mFuelDESCENT
from .Mass.mFuelCLIMBAlternate import mFuelCLIMBAlternate
from .Mass.mFuelALT import mFuelALT
from .Mass.mFuelLOI import mFuelLOI
from .Mass.mFuelMAX import mFuelMAX
from .Mass.mFuelRES import mFuelRES
from .Mass.mFuelTO import mFuelTO
from .Mass.mFuelMAXcenterWT import mFuelMAXcenterWT
from .Mass.mFuelMAXinnerWT import mFuelMAXinnerWT
from .Mass.mFuelMAXouterWT import mFuelMAXouterWT
from .Mass.mFuelMAXTT import mFuelMAXTT
from .Mass.TrimTank import TrimTank
from .CoG.posCoG import posCoG
from .CoG.posCoGcenterWT import posCoGcenterWT
from .CoG.posCoGinnerWT import posCoGinnerWT
from .CoG.posCoGouterWT import posCoGouterWT
from .CoG.posCoGTT import posCoGTT
from aerotess.corrected.Handler.Component import component


class fuel(component):
    '''
    The fuel component. 
    
    As performance and and mission fuel calculations are lengthy there is a separate 
    component for both fuel and performance.
    
    In this component also the maximum fuel that can be stored in the aircraft is calculated  
    '''

    def __init__(self, aircraft, parent=None):
        '''
        initializes fuel object
        mostly used for documentation
        establishes link to the aircraft class
        '''
        component.__init__(self, parent)
        self.id = 'fuel'
        self.aircraft = aircraft
        self.level = 2

        #Mass
        self.mFuelMAX = mFuelMAX(parent=self)
        self.mFuelMAXcenterWT = mFuelMAXcenterWT(parent=self)
        self.mFuelMAXinnerWT = mFuelMAXinnerWT(parent=self)
        self.mFuelMAXouterWT = mFuelMAXouterWT(parent=self)
        self.mFuelMAXTT = mFuelMAXTT(parent=self)
        self.mFM = mFM(parent=self,
                       cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/fuel/massDescription/mass')
        self.mFuelCLIMB = mFuelCLIMB(parent=self)
        self.mFuelDESCENT = mFuelDESCENT(parent=self)
        self.mFuelCR = mFuelCR(parent=self)
        self.mFuelTO = mFuelTO(parent=self)
        self.mFuelCLIMBAlternate = mFuelCLIMBAlternate(parent=self)
        self.mFuelALT = mFuelALT(parent=self)
        self.mFuelLOI = mFuelLOI(parent=self)
        self.mFuelRES = mFuelRES(parent=self)
        self.TrimTank = TrimTank(parent=self)
        
        # CoG
        self.posCoG = posCoG(parent=self)
        self.posCoGcenterWT = posCoGcenterWT(parent=self)
        self.posCoGinnerWT = posCoGinnerWT(parent=self)
        self.posCoGouterWT = posCoGouterWT(parent=self)
        self.posCoGTT = posCoGTT(parent=self); _physics.fuel_inputs(self)

###################################################################################################
#EOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFE#
###################################################################################################        
    

        
import aerotess.corrected._physics as _physics
