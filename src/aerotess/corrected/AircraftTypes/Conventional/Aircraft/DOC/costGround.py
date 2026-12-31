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

class costGround(parameter):
    """
    The ground handling costs per flight hour
    
    :Unit: [EU/h]
    """

    def __init__(self, value=0.0, unit='EU/h', parent='', cpacsPath=''):
        super(costGround, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the ground handling costs per flight hour
                
        :Source: TU Berlin - Simplified DOC model, J. Thorbeck (remarks by D. Scholz)
                http://www.fzt.haw-hamburg.de/pers/Scholz/Aero/TU-Berlin_DOC-Method_with_remarks_13-09-19.pdf         
        """
        mPayload = self.parent.payload.mPayload.getValue()
        tFlight = self.parent.tFlight.getValue()
        pricePayload = 0.1
        costGround = pricePayload * mPayload / tFlight
        return costGround

    def calcQUICE(self):
        """
        Calculates the ground handling costs per flight hour
        The calculation method stems from the QUICE project 
        
        :Source: Analyse und Vergleich von DOC-Modellen zur Etablierung eines gemeinsam genutzten Rechenmodells bei Airbus und Universitaeten, M. Weiss, 2008
        """
        mPayload = self.parent.payload.mPayload.getValue()
        tFlight = self.parent.tFlight.getValue()
        handlingFee = 0.1
        cost = py2_div(handlingFee * mPayload, tFlight)
        return cost

    def calcKundu(self):
        """
        Calculates the ground handling costs per flight hour
        
        :Source: Aircraft Design, A. Kundu, 2010, p.546
        """
        mPayload = self.parent.payload.mPayload.getValue()
        tFlight = self.parent.tFlight.getValue()
        USDexchangeEURO = self.parent.USDexchangeEURO.getValue()
        cost = py2_div(100.0 * mPayload * USDexchangeEURO, 1000.0 * tFlight)
        return cost
