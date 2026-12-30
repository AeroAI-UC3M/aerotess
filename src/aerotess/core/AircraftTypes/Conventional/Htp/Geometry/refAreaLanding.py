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
from aerotess.core._py3exp_compat import py2_div, py2_pow
from cmath import sqrt, pi, cos, tan, atan
import numpy as np
from aerotess.core.Handler.Parameter import parameter

class refAreaLanding(parameter):
    """
    The reference area of the horizontal tailplane
    
    :Unit: [m2]
    
    :Author: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
    """

    def __init__(self, value=0.0, unit='m2', parent='', cpacsPath=''):
        super(refAreaLanding, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the reference area for the HTP from the maximum value of the different calculations.
        :Source: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
        """
        refAreaStability = self.calcStability()
        refAreaControl = self.calcControl()
        refAreaGoAround = self.calcGoAround()
        refAreaStability = refAreaStability.real
        refAreaControl = refAreaControl.real
        refAreaGoAround = refAreaGoAround.real
        refAreaLanding = max(refAreaStability, refAreaControl, refAreaGoAround)
        return refAreaLanding

    def calcStability(self):
        """
        Calculates the reference area for the HTP from the equilibrium of the moments during the landing phase.
        It is calculated the area of the HTP, for which the aircraft is natural stable in case of the maximum aft posCoG.
        
        :Source: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
        """
        aAP = self.parent.aircraft.atmosphere.aAP.getValue()
        aspectRatioWing = self.parent.aircraft.wing.aspectRatio.getValue()
        phi50Wing = self.parent.aircraft.wing.phi50.getValue()
        wingxMAC25 = self.parent.aircraft.wing.xMAC25.getValue()
        wingcMAC = self.parent.aircraft.wing.cMAC.getValue()
        wingrefArea = self.parent.aircraft.wing.refArea.getValue()
        lHT = self.parent.lHT.getValue()
        static_margin = self.parent.aircraft.static_margin.getValue()
        CLalphaHTP = self.parent.CLalphaHTP_TO.getValue()
        wsL = self.parent.aircraft.wsL.getValue()
        cLL = self.parent.aircraft.cLL.getValue()
        rhoAP = self.parent.aircraft.atmosphere.rhoAP.getValue()
        DPR = self.parent.DPR.getValue()
        dalphaW_dalpha = self.parent.detadalpha.getValue()
        vL = sqrt(py2_div(2 * wsL * 9.81, rhoAP * cLL)) * 1.2
        machL = py2_div(vL, aAP)
        qL = py2_div(rhoAP, 2) * py2_pow(vL, 2)
        qHTP_L = DPR * qL
        CLalphaWing = py2_div(2 * pi * aspectRatioWing, 2 + py2_pow(py2_pow(aspectRatioWing, 2) * (py2_pow(tan(py2_div(phi50Wing * pi, 180)), 2) + 1 - py2_pow(machL, 2)) + 4, 0.5))
        CLalphaWing = CLalphaWing.real
        posCoGMAX = self.parent.aircraft.posCoGMAX.posCoGMAX_fuel_pay
        refAreaStability_var = py2_div(wingrefArea * py2_div(qL, qHTP_L) * (CLalphaWing * (posCoGMAX - wingxMAC25 - static_margin * wingcMAC)), CLalphaHTP * (1 - dalphaW_dalpha) * (lHT - posCoGMAX + wingxMAC25 + static_margin * wingcMAC))
        refAreaStability = refAreaStability_var.max()
        if refAreaStability < 0:
            refAreaStability = 1.0
        return refAreaStability

    def calcControl(self):
        """
        Calculates the reference area for the HTP from the equilibrium of the moments during the landing phase.
        It is calculated the area of the HTP, so that the aircraft can be stabilized in case of the minimum fwd posCoG.
        
        :Source: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
        """
        mLM = self.parent.aircraft.mLM.getValue()
        cLMAXht = self.parent.cLMAXht.getValue()
        rhoAP = self.parent.aircraft.atmosphere.rhoAP.getValue()
        wingxMAC25 = self.parent.aircraft.wing.xMAC25.getValue()
        wingcMAC = self.parent.aircraft.wing.cMAC.getValue()
        wingcM0L = self.parent.aircraft.wing.cM0L.getValue()
        wingrefArea = self.parent.aircraft.wing.refArea.getValue()
        lHT = self.parent.lHT.getValue()
        aspectRatio = self.parent.aircraft.wing.aspectRatio.getValue()
        oswald = self.parent.aircraft.wing.oswald.getValue()
        cD0 = self.parent.aircraft.cD0.getValue()
        nEngine = self.parent.aircraft.engine.nEngine.getValue()
        DPR = self.parent.DPR.getValue()
        zEngine = -self.parent.aircraft.engine.zEngine.getValue()
        wsL = self.parent.aircraft.wsL.getValue()
        cLL = self.parent.aircraft.cLL.getValue()
        rhoAP = self.parent.aircraft.atmosphere.rhoAP.getValue()
        vL = sqrt(py2_div(2 * wsL * 9.81, rhoAP * cLL)) * 1.2
        qL = py2_div(rhoAP, 2) * py2_pow(vL, 2)
        qHTP_L = DPR * qL
        cLMAXht = -cLMAXht
        elementsNotToConsider = np.where(self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay[self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay > mLM])
        posCoGMIN = np.delete(self.parent.aircraft.posCoGMAX.posCoGMIN_fuel_pay, elementsNotToConsider)
        posCoGMAX = np.delete(self.parent.aircraft.posCoGMAX.posCoGMAX_fuel_pay, elementsNotToConsider)
        m_TOW_fuel_pay = np.delete(self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay, elementsNotToConsider)
        cLL_var = py2_div(2 * m_TOW_fuel_pay * 9.81, rhoAP * py2_pow(vL, 2) * wingrefArea)
        cDL_var = cD0 + py2_div(py2_pow(cLL_var, 2), pi * aspectRatio * oswald)
        thrust_L_var = py2_div(rhoAP, 2) * py2_pow(vL, 2) * cDL_var * wingrefArea
        if zEngine > 0:
            thrustL = thrust_L_var * 0
        else:
            thrustL = thrust_L_var
        refAreaControl_var_min = py2_div(qL, qHTP_L * cLMAXht * lHT) * (py2_div(m_TOW_fuel_pay * 9.81, qL * wingrefArea) * (posCoGMIN - wingxMAC25) + wingcM0L * wingcMAC + py2_div(thrustL * nEngine * zEngine, qL * wingrefArea)) * wingrefArea
        refAreaControl_var_max = py2_div(qL, qHTP_L * cLMAXht * lHT) * (py2_div(m_TOW_fuel_pay * 9.81, qL * wingrefArea) * (posCoGMAX - wingxMAC25) + wingcM0L * wingcMAC + py2_div(thrustL * nEngine * zEngine, qL * wingrefArea)) * wingrefArea
        refAreaControl_min = refAreaControl_var_min.max()
        refAreaControl_max = refAreaControl_var_max.min()
        refAreaControl = max(refAreaControl_min, refAreaControl_max)
        return refAreaControl

    def calcGoAround(self):
        """
        Calculates the reference area for the HTP from the equilibrium of the moments during the landing phase.
        It is calculated the area of the HTP in case of full thrust, so that the aircraft can be stabilized in case of the minimum fwd posCoG.
        For aircraft with the engines installed below the wing, the area of the HTP has to be calculated for the maximum aft posCoG, because then
        there is less moment by the aircraft mass, which acts against the full thrust and the lift of the HPT has to be greater.
        For aircraft with the engines installed above the wing, the area of the HTP has to be calculated for the minimum fwd posCoG, because then 
        the sum of the moment of the full thrust and the aircraft mass has to be compensated by the HTP.
        minimum fwd posCoG has to be considered.
        
        :Source: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
        """
        mLM = self.parent.aircraft.mLM.getValue()
        cLMAXht = self.parent.cLMAXht.getValue()
        wingxMAC25 = self.parent.aircraft.wing.xMAC25.getValue()
        wingcMAC = self.parent.aircraft.wing.cMAC.getValue()
        wingcM0L = self.parent.aircraft.wing.cM0L.getValue()
        wingrefArea = self.parent.aircraft.wing.refArea.getValue()
        lHT = self.parent.lHT.getValue()
        nEngine = self.parent.aircraft.engine.nEngine.getValue()
        DPR = self.parent.DPR.getValue()
        zEngine = -self.parent.aircraft.engine.zEngine.getValue()
        wsL = self.parent.aircraft.wsL.getValue()
        cLL = self.parent.aircraft.cLL.getValue()
        rhoAP = self.parent.aircraft.atmosphere.rhoAP.getValue()
        vL = sqrt(py2_div(2 * wsL * 9.81, rhoAP * cLL)) * 1.2
        qL = py2_div(rhoAP, 2) * py2_pow(vL, 2)
        qHTP_L = DPR * qL
        thrust_GoA = self.parent.aircraft.engine.thrustTO.getValue()
        mu = 0.025
        elementsNotToConsider = np.where(self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay[self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay > mLM])
        posCoGMIN = np.delete(self.parent.aircraft.posCoGMAX.posCoGMIN_fuel_pay, elementsNotToConsider)
        posCoGMAX = np.delete(self.parent.aircraft.posCoGMAX.posCoGMAX_fuel_pay, elementsNotToConsider)
        m_TOW_fuel_pay = np.delete(self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay, elementsNotToConsider)
        if zEngine >= 0:
            refAreaGoAround_var_max = py2_div(qL, qHTP_L * cLMAXht * lHT) * (py2_div(m_TOW_fuel_pay * 9.81, qL * wingrefArea) * (posCoGMAX - wingxMAC25) + wingcM0L * wingcMAC + py2_div(thrust_GoA * nEngine * zEngine, qL * wingrefArea)) * wingrefArea
            refAreaGoAround_var_min = py2_div(qL, qHTP_L * -cLMAXht * lHT) * (py2_div(m_TOW_fuel_pay * 9.81, qL * wingrefArea) * (posCoGMIN - wingxMAC25) + wingcM0L * wingcMAC + py2_div(thrust_GoA * nEngine * zEngine, qL * wingrefArea)) * wingrefArea
        else:
            cLMAXht = -cLMAXht
            refAreaGoAround_var_min = py2_div(qL, qHTP_L * cLMAXht * lHT) * (py2_div(m_TOW_fuel_pay * 9.81, qL * wingrefArea) * (posCoGMIN - wingxMAC25) + wingcM0L * wingcMAC + py2_div(thrust_GoA * nEngine * zEngine, qL * wingrefArea)) * wingrefArea
            refAreaGoAround_var_max = py2_div(qL, qHTP_L * cLMAXht * lHT) * (py2_div(m_TOW_fuel_pay * 9.81, qL * wingrefArea) * (posCoGMAX - wingxMAC25) + wingcM0L * wingcMAC + py2_div(thrust_GoA * nEngine * zEngine, qL * wingrefArea)) * wingrefArea
        refAreaGoAround_min = refAreaGoAround_var_min.max()
        refAreaGoAround_max = refAreaGoAround_var_max.max()
        refAreaGoAround = max(refAreaGoAround_min, refAreaGoAround_max)
        return refAreaGoAround
