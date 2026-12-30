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
from aerotess.core.Handler.Parameter import parameter

class costEmissionTrade(parameter):
    """
    The cost arising from European Emission Trading per flight hour
    
    :Unit: [EU/h]
    """

    def __init__(self, value=0.0, unit='EU/h', parent='', cpacsPath=''):
        super(costEmissionTrade, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the emission cost from the EU-Emission Trading Scheme
        
        :Source: Evaluation of worldwide Noise and Pollutant Emission Cost for Integration into Direct Operating Cost Methods, A. Johanning, D. Scholz, DLRK, 2012. eq. 15-23
        :Source: Meeting Carbon Budgets the need for a step change, Committee on Climate Change (CCC), 2009, p. 17
        """
        mBlock = self.parent.fuel.mFM.getValue()
        tFlight = self.parent.tFlight.getValue()
        co2 = 3.15
        fiscalyear = 2012.0
        pCO2freep = 0.82
        ctCO2m = 20.0
        nmov2010 = 64418742.0
        nmovEU2010 = 17596411.0
        eCO2 = py2_div(mBlock * co2, 1000.0)
        pCO2fut = 100.0 + 2.5 * (fiscalyear - 2005)
        pCO2free = py2_div(pCO2freep, pCO2fut)
        ctCO2 = (1 - pCO2free) * ctCO2m
        nmov = nmov2010 + py2_div(4.8, 100.0) * nmov2010 * (fiscalyear - 2010)
        nmovEU = nmovEU2010 + py2_div(4.0, 100.0) * nmovEU2010 * (fiscalyear - 2010)
        pmovEU = py2_div(nmovEU, nmov)
        cost = py2_div(ctCO2 * pmovEU * eCO2, tFlight)
        return cost
