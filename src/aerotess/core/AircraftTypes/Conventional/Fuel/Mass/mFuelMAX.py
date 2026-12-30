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

class mFuelMAX(parameter):
    """
    The maximum fuel mass that can be stored in the tanks
    
    :Unit: [kg] 
    """

    def __init__(self, value=0.0, unit='kg', parent='', cpacsPath=''):
        super(mFuelMAX, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Sets the calc method to calcHeinze
        """
        self.calc = self.calcHeinze

    def calcHeinze(self):
        """
        Calculates the maximum fuel mass that can be stored in the wing from the 
        geometrical definition of a single trapezoid
        
        k Faktor from Heinze was chosen to be 0.32
        
        :Source: Entwerfen von Verkehrsflugzeugen II, W. Heinze, TU Braunschweig, 2005, pp. 169
        """
        taperRatio = self.parent.aircraft.wing.taperRatio.getValue()
        span = self.parent.aircraft.wing.span.getValue()
        cRoot = self.parent.aircraft.wing.cRoot.getValue()
        tcRoot = self.parent.aircraft.wing.airfoilr.tc.getValue()
        tcTip = self.parent.aircraft.wing.airfoilt.tc.getValue()
        k = 0.32
        density = 775
        if tcRoot != 0.0:
            brace1 = 1 + py2_div(py2_pow(taperRatio, 2) * tcTip, tcRoot) + taperRatio * sqrt(py2_div(tcTip, tcRoot))
        else:
            brace1 = 0.0
        Vtank = py2_div(py2_div(2.0, 3.0) * span, 2.0) * k * py2_pow(cRoot, 2) * tcRoot * brace1
        return Vtank * density

    def calcFLOPS(self):
        """
        Calculation of the maximum Fuel Mass from the amount of fuel that can be stored in the wing
        Calculation Method in Flops sets FWMX to 23 as default. This is altered to 23/2.2046 for SI Units
        
        :Source: Flight Optimization System (FLOPS) User's Guide,  McCullers, L.A., NASA Langeley, 2009, p. 
        """
        FWMX = py2_div(23, 2.2046)
        refArea = self.parent.aircraft.wing.refArea.getValue()
        taperRatio = self.parent.aircraft.wing.taperRatio.getValue()
        span = self.parent.aircraft.wing.span.getValue()
        tcAVG = self.parent.aircraft.wing.tcAVG.getValue()
        term1 = py2_div(tcAVG * py2_pow(py2_div(refArea, 0.092903), 2), py2_div(span, 0.3048))
        term2 = py2_div(taperRatio, py2_pow(1 + taperRatio, 2))
        FuelMass = FWMX * term1 * (1 - term2)
        return FuelMass
