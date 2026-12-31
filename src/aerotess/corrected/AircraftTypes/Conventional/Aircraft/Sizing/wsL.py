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
from aerotess.corrected.Handler.Parameter import parameter

class wsL(parameter):
    """
    The wing loading for the landing
    
    In aerodynamics, wing loading is the loaded weight of the aircraft divided 
    by the area of the wing. The faster an aircraft flies, the more lift is produced 
    by each unit area of wing, so a smaller wing can carry the same weight in 
    level flight, operating at a higher wing loading. Correspondingly, the landing 
    and take-off speeds will be higher. The high wing loading also decreases 
    maneuverability. The same constraints apply to birds and bats.
    
    :Unit: [kg/m2]
    :Wiki: http://en.wikipedia.org/wiki/Wing_loading 
    """

    def __init__(self, value=450.0, unit='kg/m2', parent='', cpacsPath=''):
        super(wsL, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        chooses the appropriate calculation method for the area loading at landing
        depending on the status of the landing field length
        
        If the status of sLFL is set to fix calcSizing will be called
        else calcWsTO is called
        """
        sLFLstatus = self.parent.sLFL.getStatus()
        if sLFLstatus == 'fix':
            self.calc = self.calcSizing
        else:
            self.calc = self.calcWsL

    def calcWsL(self):
        """
        Calculates the wing loading for landing from the wing loading for take-off and the airplane masses
        
        :Source: Airplane Design Part I, J. Roskam, DARCorporation, 2005, Fourth Edition, p. 113
        """
        mTOM = self.parent.mTOM.getValue()
        mLM = self.parent.mLM.getValue()
        wsTO = self.parent.wsTO.getValue()
        return wsTO * mLM / mTOM

    def calcSizing(self):
        """
        Calculates the wing loading for landing condition from the wing loading for take-off and the landing mass
        
        :Source: Airplane Design Part I, J. Roskam, DARCorporation, 2005, Fourth Edition, p. 113
        """
        sLFL = self.parent.sLFL.getValue()
        CLmaxL = self.parent.cLL.getValue()
        rhoAP = self.parent.atmosphere.rhoAP.getValue()
        Va = py2_pow(sLFL / 0.345569, 0.5)
        Vsl = py2_div(Va, 1.23)
        return py2_div(Vsl ** 2 * CLmaxL * rhoAP, 2) / 9.81
import aerotess.corrected._physics as _physics
