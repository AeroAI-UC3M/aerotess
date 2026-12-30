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
from cmath import pi
from aerotess.core.Handler.Parameter import parameter

class dCDOEI(parameter):
    """
    The delta in the total drag coefficient of the aircraft due to one engine inoperative
    
    :Unit: []
    :Wiki: http://en.wikipedia.org/wiki/Critical_engine
    """

    def __init__(self, value=0.0, unit='', parent='', cpacsPath=''):
        super(dCDOEI, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the drag increase due to one engine inoperative
        
        :Source: Flugzeugentwurf I, Vorlesung, V. Gollnick
        """
        dEngine = self.parent.dEngine.getValue()
        refArea = self.parent.aircraft.wing.refArea.getValue()
        fanArea = py2_div(pi * py2_pow(dEngine, 2.0), 4.0)
        return py2_div(0.3 * fanArea, refArea)
