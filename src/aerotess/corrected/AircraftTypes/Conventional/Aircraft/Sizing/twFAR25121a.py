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
from aerotess.corrected._py3exp_compat import py2_div, py2_pow
from cmath import pi
from aerotess.corrected.Handler.Parameter import parameter

class twFAR25121a(parameter):
    """
    The thrust to weight ratio for the transition climb segment
    
    The configuration is:
     
     * Take-off Flaps extended
     * Landing Gear is down
     * Full thrust on remaining engines
     * V = VLOF
     * mTOM 
    
    :Unit: [-]
    :Wiki: http://en.wikipedia.org/wiki/Thrust-to-weight_ratio
    """

    def __init__(self, value=0.0, unit='', parent='', cpacsPath=''):
        super(twFAR25121a, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the Thrust to Weight ratio for the transition climb segment
        
        :Source: Airplane Design Part I, J. Roskam, DARCorporation, 2005, Fourth Edition, p.142
        """
        nEngine = self.parent.engine.nEngine.getValue()
        cLTO = self.parent.cLTO.getValue()
        cD0 = self.parent.cD0.getValue()
        dCDOEI = self.parent.engine.dCDOEI.getValue()
        dCDTO = self.parent.wing.flap.dCDTO.getValue()
        dCDextendedLG = self.parent.landingGear.dCDextendedLG.getValue()
        oswald = self.parent.oswald.getValue()
        aspectRatio = self.parent.wing.aspectRatio.getValue()
        if nEngine == 2.0:
            climbGradient = 1e-05
        elif nEngine == 3.0:
            climbGradient = 0.003
        elif nEngine == 4.0:
            climbGradient = 0.005
        elif nEngine == 0.0:
            climbGradient = 0.0
        else:
            self.log.warning('AeroTESS Sizing: Could not determine suitable number of engines for OEI sizing!')
        cL = py2_div(cLTO, py2_pow(1.04, 2.0))
        cD = cD0 + dCDTO + dCDOEI + dCDextendedLG + cL ** 2.0 / (aspectRatio * pi * oswald)
        tw = py2_div(nEngine, nEngine - 1.0) * (cD / cL + climbGradient)
        return tw
import aerotess.corrected._physics as _physics
