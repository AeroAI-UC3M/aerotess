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

class refAreaCruise(parameter):
    """
    The reference area of the horizontal tailplane
    
    :Unit: [m2]

    :Author: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis    
    """

    def __init__(self, value=0.0, unit='m2', parent='', cpacsPath=''):
        super(refAreaCruise, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the reference area for the HTP from the maximum value of the different calculations.
        :Source: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
        """
        machCR = self.parent.aircraft.machCR.getValue()
        aCR = self.parent.aircraft.atmosphere.aCR.getValue()
        rhoCR = self.parent.aircraft.atmosphere.rhoCR.getValue()
        DPR = self.parent.DPR.getValue()
        delta_MMO = 0.05
        self.machCr_MMO = machCR + delta_MMO
        self.vCR_MMO = self.machCr_MMO * aCR
        self.qCR_MMO = py2_div(rhoCR, 2) * py2_pow(self.vCR_MMO, 2)
        self.qHTP_CR = DPR * self.qCR_MMO
        refAreaStability = self.calcStability()
        refAreaControl = self.calcControl()
        try:
            refAreaStability = refAreaStability.real
            refAreaControl = refAreaControl.real
        except ValueError:
            self.log.debug('AeroTESS CALC: Could not convert HTP areas to real')
        refAreaCruise = max(refAreaStability, refAreaControl)
        return refAreaCruise

    def calcStability(self):
        """
        Calculates the reference area for the HTP from the equilibrium of the moments during the cruise phase.
        It is calculated the area of the HTP, for which the aircraft is natural stable in case of the maximum aft posCoG.
        
        :Source: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
        """
        aspectRatioWing = self.parent.aircraft.wing.aspectRatio.getValue()
        phi50Wing = self.parent.aircraft.wing.phi50.getValue()
        wingxMAC25 = self.parent.aircraft.wing.xMAC25.getValue()
        wingcMAC = self.parent.aircraft.wing.cMAC.getValue()
        wingrefArea = self.parent.aircraft.wing.refArea.getValue()
        lHT = self.parent.lHT.getValue()
        xMAChtp = self.parent.xMAC.getValue()
        static_margin = self.parent.aircraft.static_margin.getValue()
        CLalphaHTP = self.parent.CLalphaHTP_CR.getValue()
        machCR_MMO = self.machCr_MMO
        qCR_MMO = self.qCR_MMO
        qHTP_CR = self.qHTP_CR
        dalphaW_dalpha = self.parent.detadalpha.getValue()
        x = xMAChtp - wingxMAC25
        delta_posCoG_rel = 2.0
        delta_posCoG = py2_div(delta_posCoG_rel, 100) * wingcMAC
        CLalphaWing = py2_div(2 * pi * aspectRatioWing, 2 + py2_pow(py2_pow(aspectRatioWing, 2) * (py2_pow(tan(py2_div(phi50Wing * pi, 180)), 2) + 1 - py2_pow(machCR_MMO, 2)) + 4, 0.5))
        CLalphaWing = CLalphaWing.real
        posCoGMAX = self.parent.aircraft.posCoGMAX.posCoGMAX_fuel_pay + delta_posCoG
        refAreaStability_var = py2_div(wingrefArea * py2_div(qCR_MMO, qHTP_CR) * (CLalphaWing * (posCoGMAX - wingxMAC25 - static_margin * wingcMAC)), CLalphaHTP * (1 - dalphaW_dalpha) * (lHT - posCoGMAX + wingxMAC25 + static_margin * wingcMAC))
        refAreaStability = refAreaStability_var.max()
        if refAreaStability < 0:
            refAreaStability = 1.0
        return refAreaStability

    def calcControl(self):
        """
        Calculates the reference area for the HTP from the equilibrium of the moments during the cruise phase.
        It is calculated the area of the HTP, so that the aircraft can be stabilized in case of the minimum fwd posCoG.
        
        :Source: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
        """
        cLMAXht = self.parent.cLMAXht.getValue()
        wingxMAC25 = self.parent.aircraft.wing.xMAC25.getValue()
        wingcMAC = self.parent.aircraft.wing.cMAC.getValue()
        wingrefArea = self.parent.aircraft.wing.refArea.getValue()
        lHT = self.parent.lHT.getValue()
        aspectRatio = self.parent.aircraft.wing.aspectRatio.getValue()
        oswald = self.parent.aircraft.wing.oswald.getValue()
        wingcm0 = self.parent.aircraft.wing.cM0CR.getValue()
        cD0 = self.parent.aircraft.cD0.getValue()
        nEngine = self.parent.aircraft.engine.nEngine.getValue()
        qCR_MMO = self.qCR_MMO
        qHTP_CR = self.qHTP_CR
        zEngine = -self.parent.aircraft.engine.zEngine.getValue()
        cLMAXht = -cLMAXht
        mCM = self.parent.aircraft.posCoGMAX.m_TOW_fuel_pay
        delta_posCoG_rel = 2.0
        delta_posCoG = py2_div(delta_posCoG_rel, 100) * wingcMAC
        posCoGMIN = self.parent.aircraft.posCoGMAX.posCoGMIN_fuel_pay - delta_posCoG
        posCoGMAX = self.parent.aircraft.posCoGMAX.posCoGMAX_fuel_pay + delta_posCoG
        cLCR_var = py2_div(mCM * 9.81, qCR_MMO * wingrefArea)
        cDCR_var = cD0 + py2_div(py2_pow(cLCR_var, 2), pi * aspectRatio * oswald)
        thrust_CR_var = py2_div(qCR_MMO * cDCR_var * wingrefArea, nEngine)
        if zEngine > 0:
            thrustCR = thrust_CR_var * 0
        else:
            thrustCR = thrust_CR_var
        refAreaControl_var_min = py2_div(qCR_MMO, qHTP_CR * cLMAXht * lHT) * (py2_div(mCM * 9.81, qCR_MMO * wingrefArea) * (posCoGMIN - wingxMAC25) + wingcm0 * wingcMAC + py2_div(thrustCR * nEngine * zEngine, qCR_MMO * wingrefArea)) * wingrefArea
        refAreaControl_var_max = py2_div(qCR_MMO, qHTP_CR * cLMAXht * lHT) * (py2_div(mCM * 9.81, qCR_MMO * wingrefArea) * (posCoGMAX - wingxMAC25) + wingcm0 * wingcMAC + py2_div(thrustCR * nEngine * zEngine, qCR_MMO * wingrefArea)) * wingrefArea
        refAreaControl_min = refAreaControl_var_min.max()
        refAreaControl_max = refAreaControl_var_max.min()
        refAreaControl = max(refAreaControl_min, refAreaControl_max)
        return refAreaControl
