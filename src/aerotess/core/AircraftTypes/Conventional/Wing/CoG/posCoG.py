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
from cmath import pi, tan
from aerotess.core.Handler.Parameter import parameter
rad = py2_div(pi, 180.0)

class posCoG(parameter):
    """
    The wing's center of gravity location in absolute coordinates
    
    :Unit: [m]
    """

    def __init__(self, value=0.0, unit='', parent='', cpacsPath=''):
        super(posCoG, self).__init__(value=value, unit='m', doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the coordinates of the wings center of gravity location
        Calculation Formula for a swept wing is taken
        
        *Frontspar will be estimated to be at 25% of the chord 
        *Rearspar will be estimated to be at 70% of the chord
        
        :Source: Civil Jet Aircraft Design, L.R. Jenkinson and P. Simpkin and D. Rhodes, Butterworth Heinemann, 1999, p. 148
        """
        b = self.parent.span.getValue()
        cRoot = self.parent.cRoot.getValue()
        phiLE = self.parent.phiLE.getValue()
        phiTE = self.parent.phiTE.getValue()
        xMAC = self.parent.xMAC.getValue()
        yMAC = self.parent.yMAC.getValue()
        bCG = py2_div(b * 0.35, 2.0)
        cCG = cRoot - bCG * tan(phiLE * rad) + bCG * tan(phiTE * rad)
        xCG = xMAC + tan(phiLE * rad) * (bCG - yMAC) + 0.25 * cCG + (0.7 - 0.25) * cCG * 0.7
        return xCG
