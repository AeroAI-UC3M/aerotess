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
from cmath import pi
from aerotess.corrected.Handler.Parameter import parameter
rad = pi / 180.0

class yLandingGear(parameter):
    """
    The y-position of the landing gear
    
    :Unit: [m]
    
    :Author: Patrick Goden
    """

    def __init__(self, value=0.0, unit='', parent='', cpacsPath=''):
        super(yLandingGear, self).__init__(value=value, unit='', doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the y-position of the landing gear with respect to the eta-coordinate of the wing.

        :Author: Patrick Goden
        """
        span = self.parent.aircraft.wing.span.getValue()
        etaLG = self.parent.eta.getValue()
        yLG = py2_div(span, 2) * etaLG
        return yLG
