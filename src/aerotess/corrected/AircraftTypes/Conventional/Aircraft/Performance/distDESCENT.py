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
from math import pi
from aerotess.corrected.Handler.Parameter import parameter
rad = pi / 180.0

class distDESCENT(parameter):
    """
    The distance traveled in the descent segment
    
    :Unit: [m] 
    """

    def __init__(self, value=0.0, unit='m', parent='', cpacsPath=''):
        super(distDESCENT, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the distance for the descent segment

        :Source: adapted from DLR-LY-IL Performance Tool, J. Fuchte, 2011
        """
        sigmaT = self.parent.atmosphere.sigmaCR.getValue()
        sigmaB = self.parent.atmosphere.sigmaFL15.getValue()
        IAS = self.parent.IASDESCENT.getValue()
        time = self.parent.timeDESCENT.getValue()
        tasT = _physics.tas_top(self, IAS, sigmaT)
        tasB = _physics.tas(IAS, sigmaB)
        dist = time * py2_div(tasT + tasB, 2.0)
        return dist
import aerotess.corrected._physics as _physics
