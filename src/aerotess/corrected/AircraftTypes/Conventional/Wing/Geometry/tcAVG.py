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
# Modified by the AeroTESS project (UC3M): Python 3 and corrections, see src/aerotess/corrected/MODIFICATIONS.md
from aerotess.corrected._py3exp_compat import py2_div
from cmath import cos, pi
from aerotess.corrected.Handler.Parameter import parameter
rad = pi / 180.0

class tcAVG(parameter):
    """
    The average thickness to chord ratio of the wing
    
    :Unit: [ ] 
    """

    def __init__(self, value=0.0, unit='', parent='', cpacsPath=''):
        super(tcAVG, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        If the thicknesses for root and tip are fixed calcAirfoil is chosen
        else calcSweep is chosen
        """
        if self.parent.airfoilt.tc.getStatus() == 'fix' and self.parent.airfoilr.tc.getStatus() == 'fix':
            return self.calcAirfoil()
        else:
            return self.calcSweep()

    def calcAirfoil(self):
        """
        Calculates the average thickness from the airfoils thicknesses
        
        :Source: Civil Jet Aircraft Design, L.R. Jenkinson and P. Simpkin and D. Rhodes, Butterworth Heinemann, 1999,  p. 117 
        """
        tcTIP = self.parent.airfoilt.tc.getValue()
        tcROOT = self.parent.airfoilr.tc.getValue()
        return (3.0 * tcTIP + tcROOT) / 4.0

    def calcSweep(self):
        """
        Calculates the average thickness from the sweep angle 
        
        :Source: Exercise Airplane Design, D. Schmitt, TU Muenchen, 2007, p.178
        
        .. todo:: 
        
           calc tcAVG: find the factor from diagram by Schmitt on p. 180
        """
        self.setDeviation(0.2847)
        phi25 = self.parent.phi25.getValue()
        factor = 0.114
        return py2_div(factor, cos(phi25 * rad))
