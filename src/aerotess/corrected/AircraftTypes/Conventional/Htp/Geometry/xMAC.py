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


class xMAC(parameter):
    '''
    The x position of the mean aerodynamic chord of the horizontail tailplane
    
    :Unit: [m]
    '''

    def __init__(self, value=0., unit='m', parent='', cpacsPath=''):
        super(xMAC, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent,
                                   cpacsPath=cpacsPath)

    def calc(self):
        '''
        Calculates the horizontail tail's mean aerodynamic chord's x Location (tip)
        
        :Source: Simple Geometry based on phi and dihedral
        '''
        yMAC = self.parent.yMAC.getValue()
        phi = self.parent.phiLE.getValue()
        dihedral = self.parent.dihedral.getValue()
        xRoot = self.parent.xRoot.getValue()

        return xRoot + tan(phi * rad) * yMAC
        ###################################################################################################
        #EOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFE#
        ###################################################################################################
import aerotess.corrected._physics as _physics
