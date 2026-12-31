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


class cVT(parameter):
    '''
    The vertical tail volume coefficient

    :Unit: [ ]
    '''

    def __init__(self, value=0., unit='', parent='', cpacsPath=''):
        super(cVT, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent,
                                  cpacsPath=cpacsPath)

    def calc(self):
        '''
        Calculates the vertical tail volume coefficient
        cHT is derived from the T/W Ratio, sizing for engine failure

        :Source: http://adg.stanford.edu/aa241/stability/taildesign.html
        '''
        self.setDeviation(0.193) # needs to be set by the calc method when called for later use (deviation depends on the calc method)

        Df = self.parent.aircraft.fuselage.dfus.getValue()
        lf = self.parent.aircraft.fuselage.lfus.getValue()
        Sw = self.parent.aircraft.wing.refArea.getValue()
        span = self.parent.aircraft.wing.span.getValue()

        b = (Df**2 * lf) / (Sw * span)

        return 0.0325 + 0.3375*b
