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
from aerotess.corrected.Handler.Parameter import parameter

class yMAC(parameter):
    """
    The wing's mean aerodynamic chord's y location in absolute coordinates
    
    :Unit: [m]
    """

    def __init__(self, value=0.0, unit='m', parent='', cpacsPath=''):
        super(yMAC, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the wing mean aerodynamic chord's y location
        
        :Source: Aircraft Design: A Conceptual Approach, D. P. Raymer, AIAA Education Series, 1992, Second Edition, p.49
        """
        taperRatio = self.parent.taperRatio.getValue()
        span = self.parent.span.getValue()
        return py2_div(py2_div(span, _physics.mean_chord_share(self.parent)) * (1 + 2.0 * taperRatio), 1 + taperRatio)
import aerotess.corrected._physics as _physics
