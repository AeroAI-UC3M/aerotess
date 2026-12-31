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
from aerotess.corrected._py3exp_compat import py2_div, py2_ceil
from aerotess.corrected.Handler.Parameter import parameter
import math

class costCrew(parameter):
    """
    The crew costs per flight hour
    
    :Unit: [EU/hr]
    """

    def __init__(self, value=0.0, unit='EU/hr', parent='', cpacsPath=''):
        super(costCrew, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates crew costs, method from TU Berlin

        :Source: TU Berlin - Simplified DOC model, J. Thorbeck (remarks by D. Scholz)
                http://www.fzt.haw-hamburg.de/pers/Scholz/Aero/TU-Berlin_DOC-Method_with_remarks_13-09-19.pdf
        """
        paxSeats = self.parent.payload.paxSeats.getValue()
        tFlight = self.parent.tFlight.getValue()
        flightCycles = self.parent.flightCycles.getValue()
        salaryFA = 60000.0
        salaryFC = 300000.0
        CC = 5.0
        try:
            nFA = py2_ceil(py2_div(paxSeats, 50))
        except:
            nFA = py2_ceil(py2_div(paxSeats.real, 50))
        costCrew = CC * (salaryFA * nFA + salaryFC) / (tFlight * flightCycles)
        return costCrew

    def calcQUICE(self):
        """
        Calculates the crew cost per flight hour
        The calculation method stems from the QUICE project 
        
        :Source: Analyse und Vergleich von DOC-Modellen zur Etablierung eines gemeinsam genutzten Rechenmodells bei Airbus und Universitaeten, M. Weiss, 2008
        """
        nPilot = self.parent.nPilot.getValue()
        nCabinCrew = self.parent.nCabinCrew.getValue()
        utilization = self.parent.utilization.getValue()
        flightTime = self.parent.tFlight.getValue()
        blockTime = self.parent.tBlock.getValue()
        pilotSalary = 150000.0
        attendantSalary = 60000.0
        crewComplement = 5.0
        costPilotAnnual = nPilot * pilotSalary
        costPilot = py2_div(costPilotAnnual, py2_div(utilization, blockTime))
        costCabinAnnual = nCabinCrew * attendantSalary
        costCabin = py2_div(costCabinAnnual, py2_div(utilization, blockTime))
        cost = py2_div(costCabin + costPilot, flightTime) * crewComplement
        return cost

    def calcEurocontrol(self):
        """
        Calculates the crew costs per flight hour
        
        :Source: Dynamic Cost Indexing, Aircraft Crewing - marginal delay costs, EuroControl, 2008, p. 4, tab. 2
        """
        nPilot = self.parent.nPilot.getValue()
        nCabinCrew = self.parent.nCabinCrew.getValue()
        costPilot = 0.0
        if nPilot > 0:
            costPilot = 133.54
        if nPilot > 1:
            costPilot = 133.54 + 70.53
        if nPilot > 2:
            costPilot = 2 * 186.82 + (nPilot - 2.0) * 125.31
        costCabinCrew = 0.0
        if nCabinCrew > 0:
            costCabinCrew = 42.84
        if nCabinCrew > 1:
            costCabinCrew = 42.84 + 28.51
        if nCabinCrew > 2:
            costCabinCrew = 1 * 42.84 + (nCabinCrew - 1) * 28.51
        if nCabinCrew > 5:
            costCabinCrew = 2 * 42.84 + (nCabinCrew - 2) * 28.51
        if nCabinCrew > 7:
            costCabinCrew = 3 * 42.84 + (nCabinCrew - 3) * 28.51
        cost = costPilot + costCabinCrew
        return cost
