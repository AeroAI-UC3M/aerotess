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
import time

class refAreaTakeOff(parameter):
    """
    The reference area of the horizontal tailplane for the Take Off.
    
    :Unit: [m2]

    :Author: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
    """

    def __init__(self, value=0.0, unit='m2', parent='', cpacsPath=''):
        super(refAreaTakeOff, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the reference area for the HTP from the maximum value of the different calculations.
        :Source: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
        """
        refAreaStability = self.calcStability()
        refAreaRotationStatic = self.calcRotationStatic()
        refAreaControl = self.calcControl()
        refAreaStability = refAreaStability.real
        refAreaRotationStatic = refAreaRotationStatic.real
        refAreaControl = refAreaControl.real
        refAreaTakeOff = max(refAreaStability, refAreaRotationStatic, refAreaControl)
        return refAreaTakeOff

    def calcStability(self):
        """
        Calculates the reference area for the HTP from the equilibrium of the moments during the climb phase.
        It is calculated the area of the HTP, for which the aircraft is natural stable in case of the maximum aft posCoG.
        
        :Source: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
        """
        mTOM = self.parent.aircraft.mTOM.getValue()
        rhoAP = self.parent.aircraft.atmosphere.rhoAP.getValue()
        cLTO = self.parent.aircraft.cLTO.getValue()
        refArea = self.parent.aircraft.wing.refArea.getValue()
        aspectRatioWing = self.parent.aircraft.wing.aspectRatio.getValue()
        phi50Wing = self.parent.aircraft.wing.phi50.getValue()
        rhoAP = self.parent.aircraft.atmosphere.rhoAP.getValue()
        aAP = self.parent.aircraft.atmosphere.aAP.getValue()
        wingxMAC25 = self.parent.aircraft.wing.xMAC25.getValue()
        wingcMAC = self.parent.aircraft.wing.cMAC.getValue()
        wingrefArea = self.parent.aircraft.wing.refArea.getValue()
        lHT = self.parent.lHT.getValue()
        static_margin = self.parent.aircraft.static_margin.getValue()
        CLalphaHTP = self.parent.CLalphaHTP_TO.getValue()
        DPR = self.parent.DPR.getValue()
        dalphaW_dalpha = self.parent.detadalpha.getValue()
        g = 9.81
        vs = sqrt(py2_div(2 * mTOM * g, rhoAP * cLTO * refArea))
        v2 = 1.2 * vs
        machTO = py2_div(v2, aAP)
        qR = py2_div(rhoAP, 2) * py2_pow(v2, 2)
        qHTP_TO = DPR * qR
        CLalphaWing = py2_div(2 * pi * aspectRatioWing, 2 + py2_pow(py2_pow(aspectRatioWing, 2) * (py2_pow(tan(py2_div(phi50Wing * pi, 180)), 2) + 1 - py2_pow(machTO, 2)) + 4, 0.5))
        posCoGMAX = self.parent.aircraft.posCoGMAX.posCoGMAX_fuel_pay
        refAreaStability_var = py2_div(wingrefArea * py2_div(qR, qHTP_TO) * (CLalphaWing * (posCoGMAX - wingxMAC25 - static_margin * wingcMAC)), CLalphaHTP * (1 - dalphaW_dalpha) * (lHT - posCoGMAX + wingxMAC25 + static_margin * wingcMAC))
        refAreaStability = refAreaStability_var.max()
        if refAreaStability < 0:
            refAreaStability = 1.0
        return refAreaStability

    def calcRotationStatic(self):
        """
        Calculates the reference area for the HTP from the equilibrium of the moments during the rotation phase of the aircraft.
        It is calculated the area of the HTP, for which there is enough control area to rotate the aircraft in case of the minimum fwd posCoG.
        
        :Source: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
        """
        cLMAXht = self.parent.cLMAXht.getValue()
        wingrefArea = self.parent.aircraft.wing.refArea.getValue()
        rhoAP = self.parent.aircraft.atmosphere.rhoAP.getValue()
        wingcMAC = self.parent.aircraft.wing.cMAC.getValue()
        wingxMAC25 = self.parent.aircraft.wing.xMAC25.getValue()
        wingcM0TO = self.parent.aircraft.wing.cM0TO.getValue()
        xLG = self.parent.aircraft.landingGear.xLandingGear.getValue()
        zLG = self.parent.aircraft.landingGear.zLandingGear.getValue()
        aspectRatio = self.parent.aircraft.wing.aspectRatio.getValue()
        oswald = self.parent.aircraft.wing.oswald.getValue()
        lHT = self.parent.lHT.getValue()
        cD0 = self.parent.aircraft.cD0.getValue()
        dCDTO = self.parent.aircraft.wing.flap.dCDTO.getValue()
        dCDextendedLG = self.parent.aircraft.landingGear.dCDextendedLG.getValue()
        CLRollTO = self.parent.aircraft.cLROLL.getValue()
        nEngine = self.parent.aircraft.engine.nEngine.getValue()
        mTOM = self.parent.aircraft.mTOM.getValue()
        cLTO = self.parent.aircraft.cLTO.getValue()
        refArea = self.parent.aircraft.wing.refArea.getValue()
        DPR = self.parent.DPR.getValue()
        x1 = self.parent.aircraft.sTOFL.x1
        zEngine = -self.parent.aircraft.engine.zEngine.getValue()
        g = 9.81
        vs = sqrt(py2_div(2 * mTOM * g, rhoAP * cLTO * refArea))
        v1 = vs
        v2 = 1.2 * vs
        qR = py2_div(rhoAP, 2) * py2_pow(v2, 2)
        qHTP_TO = DPR * qR
        mu = 0.025
        kR = 1.2
        posCoGMIN = self.parent.aircraft.posCoGMAX.posCoGMIN_fuel_pay
        cLTO_var = py2_div(2 * self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay * 9.81, rhoAP * py2_pow(v1, 2) * wingrefArea)
        cDTO_var = cD0 + dCDTO + dCDextendedLG + py2_div(py2_pow(cLTO_var, 2), pi * aspectRatio * oswald)
        if nEngine == 0.0 or x1 == 0.0:
            return 0.0
        thrust_TO_var = py2_div(mu * self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay * 9.81 + py2_div(rhoAP, 2) * py2_pow(v1, 2) * cDTO_var * wingrefArea + py2_div(self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay * py2_pow(v1, 2), 2 * x1), nEngine)
        if zEngine > 0:
            thrustTO = thrust_TO_var * 0
        else:
            thrustTO = thrust_TO_var
        refAreaRotationStatic_var = py2_div(py2_div(cLTO_var * qR, cLMAXht * qHTP_TO), lHT - posCoGMIN + wingxMAC25 - (xLG - posCoGMIN + mu * zLG) * (1 - py2_div(1, py2_pow(kR, 2)))) * (py2_div(xLG - posCoGMIN + mu * zLG, py2_pow(kR, 2)) - py2_div(wingcMAC * wingcM0TO, cLTO_var) - py2_div(nEngine * thrustTO * zEngine, cLTO_var * qR * wingrefArea) - (xLG - wingxMAC25 + mu * zLG) * py2_div(CLRollTO, cLTO_var)) * wingrefArea
        refAreaRotationStatic = refAreaRotationStatic_var.max()
        return refAreaRotationStatic

    def calcControl(self):
        """
        Calculates the reference area for the HTP from the equilibrium of the moments during the climb phase.
        It is calculated the area of the HTP, so that the aircraft can be stabilized in case of the minimum fwd posCoG.
        
        :Source: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
        """
        cLMAXht = self.parent.cLMAXht.getValue()
        rhoAP = self.parent.aircraft.atmosphere.rhoAP.getValue()
        wingxMAC25 = self.parent.aircraft.wing.xMAC25.getValue()
        wingcMAC = self.parent.aircraft.wing.cMAC.getValue()
        wingcM0TO = self.parent.aircraft.wing.cM0TO.getValue()
        wingrefArea = self.parent.aircraft.wing.refArea.getValue()
        lHT = self.parent.lHT.getValue()
        aspectRatio = self.parent.aircraft.wing.aspectRatio.getValue()
        oswald = self.parent.aircraft.wing.oswald.getValue()
        cD0 = self.parent.aircraft.cD0.getValue()
        dCDTO = self.parent.aircraft.wing.flap.dCDTO.getValue()
        dCDextendedLG = self.parent.aircraft.landingGear.dCDextendedLG.getValue()
        nEngine = self.parent.aircraft.engine.nEngine.getValue()
        mTOM = self.parent.aircraft.mTOM.getValue()
        cLTO = self.parent.aircraft.cLTO.getValue()
        refArea = self.parent.aircraft.wing.refArea.getValue()
        DPR = self.parent.DPR.getValue()
        zEngine = -self.parent.aircraft.engine.zEngine.getValue()
        g = 9.81
        vs = sqrt(py2_div(2 * mTOM * g, rhoAP * cLTO * refArea))
        v2 = 1.2 * vs
        x1 = self.parent.aircraft.sTOFL.x1
        qR = py2_div(rhoAP, 2) * py2_pow(v2, 2)
        qHTP_TO = DPR * qR
        mu = 0.025
        cLMAXht = -cLMAXht
        posCoGMIN = self.parent.aircraft.posCoGMAX.posCoGMIN_fuel_pay
        posCoGMAX = self.parent.aircraft.posCoGMAX.posCoGMAX_fuel_pay
        cLTO_var = py2_div(2 * self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay * 9.81, rhoAP * py2_pow(v2, 2) * wingrefArea)
        cDTO_var = cD0 + dCDTO + dCDextendedLG + py2_div(py2_pow(cLTO_var, 2), pi * aspectRatio * oswald)
        if nEngine == 0.0 or x1 == 0.0:
            return 0.0
        thrust_TO_var = py2_div(mu * self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay * 9.81 + py2_div(rhoAP, 2) * py2_pow(v2, 2) * cDTO_var * wingrefArea + py2_div(self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay * py2_pow(v2, 2), 2 * x1), nEngine)
        if zEngine > 0:
            thrustTO = thrust_TO_var * 0
        else:
            thrustTO = thrust_TO_var
        refAreaControl_var_min = py2_div(qR, qHTP_TO * cLMAXht * lHT) * (py2_div(self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay * 9.81, qR * wingrefArea) * (posCoGMIN - wingxMAC25) + wingcM0TO * wingcMAC + py2_div(thrustTO * nEngine * zEngine, qR * wingrefArea)) * wingrefArea
        refAreaControl_var_max = py2_div(qR, qHTP_TO * cLMAXht * lHT) * (py2_div(self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay * 9.81, qR * wingrefArea) * (posCoGMAX - wingxMAC25) + wingcM0TO * wingcMAC + py2_div(thrustTO * nEngine * zEngine, qR * wingrefArea)) * wingrefArea
        refAreaControl_min = refAreaControl_var_min.max()
        refAreaControl_max = refAreaControl_var_max.min()
        refAreaControl = max(refAreaControl_min, refAreaControl_max)
        return refAreaControl
