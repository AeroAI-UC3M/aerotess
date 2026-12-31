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
from math import sqrt, e
from aerotess.corrected.Handler.Parameter import parameter

class thrustTOISA(parameter):
    """
    Takeoff thrust for one engine. Conditions for sea-level, standard day
    
    :Unit: [N]
	"""

    def __init__(self, value=0.0, unit='N', parent='', cpacsPath=''):
        super(thrustTOISA, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def cpacsImport(self, path=''):
        """
        .. note: 

           due to the VAMP-chain we skip this import to allow a scaling of the TWDat values
        """
        self.setStatus('calc')
        pass

    def calc(self):
        """
        chooses the appropriate calculation method for the thrust at takeoff
        depending on the status of the takeoff field length
        """
        self.calc = self.calctwTO
        return self.calc()

    def calcThrustCR(self):
        """
        Calculates the takeoff thrust backwards from the cruise thrust
        
        :Source: TU Berlin Aircraft Design Course I
        """
        bypassRatio = self.parent.bypassRatio.getValue()
        thrustCR = self.parent.thrustCR.getValue()
        rhoAP = self.parent.aircraft.atmosphere.rhoAP.getValue()
        rhoCR = self.parent.aircraft.atmosphere.rhoCR.getValue()
        machCR = self.parent.aircraft.atmosphere.MaCR.getValue()
        rho = py2_div(rhoCR, rhoAP)
        p = 0.19
        eTerm = py2_pow(e, -0.35 * machCR * p * sqrt(bypassRatio))
        D = 0.8
        return py2_div(thrustCR, D * rho * eTerm)

    def calctwTO(self):
        """
        Calculates the takeoff thrust from the thrust to weight ratio!
        
        The thrust to weight ratios from FAR are calculated to standard atmosphere at SL and deltaT = 0.

        :Source: Uebungen im Fach Flugzeugbau, K. Kuhlmann, RWTH Aachen, 2006/2007, p. 10, eq. 30
        """
        thrustTO = self.parent.thrustTO.getValue()
        TAP = self.parent.aircraft.atmosphere.TAP.getValue()
        pAP = self.parent.aircraft.atmosphere.pAP.getValue()
        thrustCorr = py2_div(thrustTO, py2_div(pAP, 101325.0))
        return thrustCorr
import aerotess.corrected._physics as _physics
