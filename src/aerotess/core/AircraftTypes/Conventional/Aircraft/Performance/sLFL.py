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
from aerotess.core._py3exp_compat import py2_div, py2_pow
from cmath import sqrt
from aerotess.core.Handler.Parameter import parameter

class sLFL(parameter):
    """
    The landing field length
    
    :Unit: [m] 
    """

    def __init__(self, value=0.0, unit='m', parent='', cpacsPath=''):
        super(sLFL, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the landing field length from the wing loading and the maximum lift at landing. 
        All calculations are on sea level
        
        :Source: Airplane Design Part I, J. Roskam, DARCorporation, 2005, Fourth Edition, p.111, eq. 3.15-3.16
        """
        wsL = self.parent.wsL.getValue()
        cLL = self.parent.cLL.getValue()
        rhoAP = self.parent.atmosphere.rhoAP.getValue()
        Vs = sqrt(py2_div(2 * wsL * 9.81, rhoAP * cLL))
        Va = 1.3 * Vs * 3.6
        self.parent.vAPPR = parameter(Va, name='vAPPR', parent=self.parent)
        return 0.3048 * 0.3 * py2_pow(0.539956803, 2) * py2_pow(Va, 2)
