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
rad = py2_div(pi, 180.0)

class span(parameter):
    """
    Calculates the span of the aileron (note: only one aileron is considered).

    :Unit: [m]

    :Source: 
    
    :Author: Lisanne van Veen
    """

    def __init__(self, value=0.0, unit='m', parent='', cpacsPath=''):
        super(span, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        The function is a statistical relation obtained by analyzing data of large passenger aircraft.
        The design space of this equation is: 
        
        * refAreaWing 72.72 - 845 m2
        * spanWing 26 - 79.80 m  
        
        :Source: 
        """
        refAreaWing = self.parent.wing.refArea.getValue()
        spanWing = self.parent.wing.span.getValue()
        spanAileron = 32.43620817 + 0.1721355984 * refAreaWing - 2.365222202 * spanWing + 0.0001950695041 * py2_pow(refAreaWing, 2) - 0.006121042359 * spanWing * refAreaWing + 0.04726846056 * py2_pow(spanWing, 2)
        return py2_div(spanAileron, 2.0)
