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
from cmath import pi, sin, tan
from aerotess.core.Handler.Parameter import parameter
rad = py2_div(pi, 180.0)

class timeCLIMBAlternate(parameter):
    """
    The time in the  climb segment 
    
    :Unit: [s]
    """

    def __init__(self, value=0.0, unit='s', parent='', cpacsPath=''):
        super(timeCLIMBAlternate, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the time for the climb segment to alternate
        
        :Source: adapted from DLR-LY-IL Performance Tool, J. Fuchte, 2011
        """
        altT = self.parent.atmosphere.hFL160.getValue()
        altB = self.parent.atmosphere.hFL15.getValue()
        sigmaT = self.parent.atmosphere.sigmaFL160.getValue()
        sigmaB = self.parent.atmosphere.sigmaFL15.getValue()
        IAS = self.parent.IASCLIMB.getValue()
        gamma = self.parent.gammaCLIMB.getValue()
        tasT = IAS * sigmaT
        tasB = IAS * sigmaB
        if sin(gamma * rad) != 0.0 and tasT + py2_div(tasB, 2.0) != 0.0:
            time = py2_div((altT - altB) * tan((90 - gamma) * rad), tasT + py2_div(tasB, 2.0))
            return time
