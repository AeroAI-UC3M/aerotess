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
from cmath import pi, tan, sqrt
from aerotess.core.Handler.Parameter import parameter
rad = py2_div(pi, 180.0)

class expArea(parameter):
    """
    The exposed area of the wing
    
    :Unit: [m2] 
    :Wiki: http://adg.stanford.edu/aa241/wingdesign/winggeometry.html
    """

    def __init__(self, value=0.0, unit='m2', parent='', cpacsPath=''):
        super(expArea, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the exposed Area of the horizontal tail depending on the location value.
        If the location value of the engine is equal to 1, configuration is conventional.
        else it is T-tail.
        """
        location = self.parent.location.getValue()
        if location == 1.0:
            self.calc = self.calcConventional
        else:
            self.calc = self.calcTtail

    def calcConventional(self):
        """
        Calculates the exposed Area by subtracting a trapezoid from the reference area
        The trapezoid has the lengths a = cRoot, c = cInter, where cInter is the chord at the fuselage/wing intersection
        and h = yfus, where yfus is the y coordinate of the wing/fuselage intersection  
        """
        refArea = self.parent.refArea.getValue()
        cRoot = self.parent.cRoot.getValue()
        cTip = self.parent.cTip.getValue()
        span = py2_div(self.parent.span.getValue(), 2.0)
        dfus = self.parent.aircraft.fuselage.dfus.getValue()
        zRoot = self.parent.zRoot.getValue()
        yfus = sqrt(py2_div(py2_pow(dfus, 2), 4.0) - py2_pow(zRoot, 2))
        cInter = cRoot + py2_div(cTip - cRoot, span) * yfus
        result = refArea - py2_div(cRoot + cInter, 2) * yfus * 2.0
        return result

    def calcTtail(self):
        """


        """
        refArea = self.parent.refArea.getValue()
        return refArea
