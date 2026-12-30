"""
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
"""
# Modified by the AeroTESS project (UC3M) for Python 3: see src/aerotess/core/MODIFICATIONS.md
from aerotess.core._py3exp_compat import py2_div
from aerotess.core.Handler.Parameter import parameter

class inflation(parameter):
    """
    The inflation matrix used for the calculation of the direct operating costs
    
    :Unit: [ ]
    """

    def __init__(self, value=0.0, unit='', parent='', cpacsPath=''):
        super(inflation, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the inflation to be used in DOC - returns the price 
        escalation from an origin to a target year
        
        :Source: adapted from DLR-LY-IL DOC Tool, S. Langhans, 2010
        :Author: Momchil Dimchev
        """
        year_origin = 2001
        year_target = 2011
        for i in range(2):
            if i == 0:
                year = year_origin
            else:
                year = year_target
            m3 = py2_div(150.0 - 141.0, 1994.0 - 1992.0)
            t3 = 141.0
            x3 = 1992.0
            CPI = m3 * (year - x3) + t3
            if i == 0:
                CPI_origin = CPI
            else:
                CPI_target = CPI
        return py2_div(CPI_target, CPI_origin)
