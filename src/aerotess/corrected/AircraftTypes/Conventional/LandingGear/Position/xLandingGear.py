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
from cmath import pi, tan

from aerotess.corrected.Handler.Parameter import parameter


rad = pi / 180.


class xLandingGear(parameter):
    '''
    The x-position of the main landing gear
    
    :Unit: [m]
    
    :Author: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
    '''

    def __init__(self, value=0., unit='', parent='', cpacsPath=''):
        super(xLandingGear, self).__init__(value=value, unit='', doc=self.__doc__, status='init', parent=parent,
                                  cpacsPath=cpacsPath)

    def calc(self):
        '''
        Calculates the x-position of the landing gear:

        Two possible sizing criteria will be compared:

        * eta location: derived from statistics, determines the position of the landing gear with reference to the wing
        * cog position: the landing gear should be located a certain percentage behind the cog
        '''    
        posCoGMax = self.parent.aircraft.posCoGMAX.getValue()
        cMAC = self.parent.aircraft.wing.cMAC.getValue()

        xLG_cog = posCoGMax + .1 * cMAC

        return xLG_cog
