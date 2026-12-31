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
from aerotess.corrected.Handler.Parameter import parameter


class posCoGOEM(parameter):
    '''
    The x position of the center of gravity of the empty aircraft (OEM).
    
    :Unit: [m]
    '''

    def __init__(self, value=0., unit='', parent='', cpacsPath=''):
        super(posCoGOEM, self).__init__(value=value, unit='m', doc=self.__doc__, status='init', parent=parent,
                                     cpacsPath=cpacsPath)

    def calc(self):
        '''
        Calculates the x location for the overall center of gravity for the empty aircraft (OEM).

        Note that the pylon is located where the engine is. Furthremore, the Operator installed items are also located
        in the fuselage cog.
        '''
        oEM = self.parent.oEM.getValue()

        #Begin with single moments
        Me = self.parent.engine.posCoG.getValue() * self.parent.engine.mEngine.getValue()
        Mp = self.parent.engine.posCoG.getValue() * self.parent.pylon.mPylon.getValue()
        Mw = self.parent.wing.posCoG.getValue() * self.parent.wing.mWing.getValue()
        Mhtp = self.parent.htp.posCoG.getValue() * self.parent.htp.mHtp.getValue()
        Mvtp = self.parent.vtp.posCoG.getValue() * self.parent.vtp.mVtp.getValue()
        Mf = self.parent.fuselage.posCoG.getValue() * self.parent.fuselage.mFuselage.getValue()
        Msys = self.parent.systems.posCoG.getValue() * self.parent.systems.mSystems.getValue()
        Mlg = self.parent.landingGear.xLandingGear.getValue() * self.parent.landingGear.mLandingGear.getValue()
        Mng = self.parent.landingGear.xNoseGear.getValue() * self.parent.landingGear.mNoseGear.getValue()

        #OIM to the fuselage section
        MOIM = self.parent.fuselage.posCoG.getValue() * self.parent.oIM.getValue()

        absPos = (Me + Mw + Mhtp + Mvtp + Mf + MOIM + Msys + Mlg + Mng + Mp) / (oEM)
        return absPos
