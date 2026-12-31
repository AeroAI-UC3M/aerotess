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


class cRoot(parameter):
    '''
    The root chord of the vtp
    
    :Unit: [m]
    '''

    def __init__(self, value=1., unit='m', parent='', cpacsPath=''):
        super(cRoot, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent,
                                 cpacsPath=cpacsPath)

    def calc(self):
        '''
        Calculates the root chord from area, span and taper Ratio 

        :Source: Aircraft Design: A Conceptual Approach, D. P. Raymer, AIAA Education Series, 1992, Second Edition, p.139
        '''
        self.setDeviation(0.0481)  # needs to be set by the calc method when called for later use (deviation depends on the calc method)
        
        refArea = self.parent.refArea.getValue()
        span = self.parent.span.getValue()
        taperRatio = self.parent.taperRatio.getValue()

        if span == 0.:
            self.log.warning('AeroTESS GEOMETRY: Cannot calculate %s due to division by zero. It will be reset to one!' % self.longName)
            return 1.
        chord = 2 * refArea / (span * (1 + taperRatio))
        if chord < 0.:
            self.log.warning('AeroTESS GEOMETRY: Calculated %s is negative and will be reset to one!' % self.longName)
            chord = 1.
        return chord

        ###################################################################################################
        # EOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFE#
        ###################################################################################################
