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


class MaFL1(parameter):
    '''
    machNumber at FL100 
    '''

    def __init__(self, value=0., unit='', parent='', cpacsPath='', **kwargs):
        super(MaFL1, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent,
                                      cpacsPath=cpacsPath, **kwargs)

    def calc(self):
        '''
        calculates the machnumber at FL1
        @Source: ISA standard atmosphere
        @Discipline: Atmosphere
        @Method: Parameter 
        '''
        pass
        #        tasFL1   = self.parent.TASFL1.getValue()
        #        aFL1     = self.parent.aFL1.getValue()
        #
        #        if aFL1 != 0.:
        #            return tasFL1 / aFL1
        #        else:
        #            self.printDivisionbyZeroError(['aFL1'])
        ###################################################################################################
        #EOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFEOFE#
        ###################################################################################################