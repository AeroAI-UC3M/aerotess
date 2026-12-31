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

from .Airport.TAP import TAP
from .Airport.aAP import aAP
from .Airport.hAP import hAP
from .Airport.rhoAP import rhoAP
from .Airport.sigmaAP import sigmaAP
from .Cruise.EASCR import EASCR
from .Cruise.MaCR import MaCR
from .Cruise.TASCR import TASCR
from .Cruise.TCR import TCR
from .Cruise.aCR import aCR
from .Cruise.hCR import hCR
from .Cruise.myCR import myCR
from .Cruise.nyCR import nyCR
from .Cruise.qCR import qCR
from .Cruise.rhoCR import rhoCR
from .Cruise.sigmaCR import sigmaCR
from .FL1.EASFL1 import EASFL1
from .FL1.MaFL1 import MaFL1
from .FL1.TASFL1 import TASFL1
from .FL1.TFL1 import TFL1
from .FL1.aFL1 import aFL1
from .FL1.hFL1 import hFL1
from .FL1.myFL1 import myFL1
from .FL1.nyFL1 import nyFL1
from .FL1.qFL1 import qFL1
from .FL1.rhoFL1 import rhoFL1
from .FL1.sigmaFL1 import sigmaFL1
from .FL15.EASFL15 import EASFL15
from .FL15.MaFL15 import MaFL15
from .FL15.TASFL15 import TASFL15
from .FL15.TFL15 import TFL15
from .FL15.aFL15 import aFL15
from .FL15.hFL15 import hFL15
from .FL15.myFL15 import myFL15
from .FL15.nyFL15 import nyFL15
from .FL15.qFL15 import qFL15
from .FL15.rhoFL15 import rhoFL15
from .FL15.sigmaFL15 import sigmaFL15
from .FL160.EASFL160 import EASFL160
from .FL160.MaFL160 import MaFL160
from .FL160.TASFL160 import TASFL160
from .FL160.TFL160 import TFL160
from .FL160.aFL160 import aFL160
from .FL160.hFL160 import hFL160
from .FL160.myFL160 import myFL160
from .FL160.nyFL160 import nyFL160
from .FL160.qFL160 import qFL160
from .FL160.rhoFL160 import rhoFL160
from .FL160.sigmaFL160 import sigmaFL160
from aerotess.corrected.Handler.Component import component
from .Airport.pAP import pAP
from .Airport.deltaT import deltaT


#@todo: think about implementing functions
class atmosphere(component):
    '''
    standard atmosphere class
    
    divided into several "disciplines" that contain different altitudes and mach numbers
    
    .. todo::
       
       Think about implementing the atmosphere into the lib functions
    '''

    def __init__(self, aircraft, parent=None):
        '''
        @Method: Component Constructor
        '''
        component.__init__(self, parent)
        self.id = 'atmosphere'
        self.aircraft = aircraft
        self.level = 2

        #Airport Level
        self.hAP = hAP(parent=self, discipline='Atmosphere')
        self.aAP = aAP(parent=self, discipline='Atmosphere')
        self.pAP = pAP(parent=self, discipline='Atmosphere')
        self.rhoAP = rhoAP(parent=self, discipline='Atmosphere')
        self.sigmaAP = sigmaAP(parent=self, discipline='Atmosphere')
        self.TAP = TAP(parent=self, discipline='Atmosphere')
        self.deltaT = deltaT(parent=self, discipline='Atmosphere')

        #CruiseLevel
        self.aCR = aCR(parent=self, discipline='Atmosphere')
        self.EASCR = EASCR(parent=self, discipline='Atmosphere')
        self.hCR = hCR(parent=self, discipline='Atmosphere')
        self.MaCR = MaCR(parent=self, discipline='Atmosphere')
        self.myCR = myCR(parent=self, discipline='Atmosphere')
        self.nyCR = nyCR(parent=self, discipline='Atmosphere')
        self.qCR = qCR(parent=self, discipline='Atmosphere')
        self.rhoCR = rhoCR(parent=self, discipline='Atmosphere')
        self.sigmaCR = sigmaCR(parent=self, discipline='Atmosphere')
        self.TASCR = TASCR(parent=self, discipline='Atmosphere')
        self.TCR = TCR(parent=self, discipline='Atmosphere')

        #FL15
        self.aFL15 = aFL15(parent=self, discipline='Atmosphere')
        self.EASFL15 = EASFL15(parent=self, discipline='Atmosphere')
        self.hFL15 = hFL15(parent=self, discipline='Atmosphere')
        self.MaFL15 = MaFL15(parent=self, discipline='Atmosphere')
        self.myFL15 = myFL15(parent=self, discipline='Atmosphere')
        self.nyFL15 = nyFL15(parent=self, discipline='Atmosphere')
        self.qFL15 = qFL15(parent=self, discipline='Atmosphere')
        self.rhoFL15 = rhoFL15(parent=self, discipline='Atmosphere')
        self.sigmaFL15 = sigmaFL15(parent=self, discipline='Atmosphere')
        self.TASFL15 = TASFL15(parent=self, discipline='Atmosphere')
        self.TFL15 = TFL15(parent=self, discipline='Atmosphere')

        #FL1
        self.aFL1 = aFL1(parent=self, discipline='Atmosphere')
        self.EASFL1 = EASFL1(parent=self, discipline='Atmosphere')
        self.hFL1 = hFL1(parent=self, discipline='Atmosphere')
        self.MaFL1 = MaFL1(parent=self, discipline='Atmosphere')
        self.myFL1 = myFL1(parent=self, discipline='Atmosphere')
        self.nyFL1 = nyFL1(parent=self, discipline='Atmosphere')
        self.qFL1 = qFL1(parent=self, discipline='Atmosphere')
        self.rhoFL1 = rhoFL1(parent=self, discipline='Atmosphere')
        self.sigmaFL1 = sigmaFL1(parent=self, discipline='Atmosphere')
        self.TASFL1 = TASFL1(parent=self, discipline='Atmosphere')
        self.TFL1 = TFL1(parent=self, discipline='Atmosphere')
        
        #FL160
        self.aFL160 = aFL160(parent=self, discipline='Atmosphere')
        self.EASFL160 = EASFL160(parent=self, discipline='Atmosphere')
        self.hFL160 = hFL160(parent=self, discipline='Atmosphere')
        self.MaFL160 = MaFL160(parent=self, discipline='Atmosphere')
        self.myFL160 = myFL160(parent=self, discipline='Atmosphere')
        self.nyFL160 = nyFL160(parent=self, discipline='Atmosphere')
        self.qFL160 = qFL160(parent=self, discipline='Atmosphere')
        self.rhoFL160 = rhoFL160(parent=self, discipline='Atmosphere')
        self.sigmaFL160 = sigmaFL160(parent=self, discipline='Atmosphere')
        self.TASFL160 = TASFL160(parent=self, discipline='Atmosphere')
        self.TFL160 = TFL160(parent=self, discipline='Atmosphere')

        #Constants
        self.R_s = 287.05                # spezifische Gaskonstante der Luft
        self.kappa = 1.4                   # Adiabatenkoeff.
        self.g = 9.81                  # Erdbeschnleunigung
        self.beta = 1.458e-6              # Sutherland Konstante
        self.S_Sutherland = 110.4                 # [K] Sutherland Temperatur
        self.HA = [0, 11000, 20000]
        self.gammaH = [-0.0065, 0, 0.001]
        self.TA = [288.15, 216.65, 216.65]
        self.pA = [101325, 22620, 5469]
        self.rhoA = [1.225, 0.3637, 0.0879]

###################################################################################################
#EOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFE#
###################################################################################################
