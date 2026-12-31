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
from aerotess.corrected._py3exp_compat import py2_pow
from aerotess.corrected.Handler.Parameter import parameter

class lEngine(parameter):
    """
    length of the engine

    :Unit: [m]
    """

    def __init__(self, value=0.0, unit='m', parent='', cpacsPath=''):
        super(lEngine, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        calculates the length of the engine from Thrust and Mach No

        :Source: Aircraft Design: A Conceptual Approach, D. P. Raymer, AIAA Education Series, 1992, Second Edition, p.  198, Eq. 10.5
        """
        machCR = self.parent.aircraft.machCR.getValue()
        Tto = self.parent.thrustTO.getValue()
        return 0.49 * py2_pow(Tto / 1000.0, 0.4) * py2_pow(machCR, 0.2)
