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
from cmath import sqrt, pi
from aerotess.corrected.Handler.Parameter import parameter

class sTOFL(parameter):
    """
    The take-off field length for airport conditions, i.e. influenced by temperature and altitude 
    
    :Unit: [m]
    """

    def __init__(self, value=0.0, unit='m', parent='', cpacsPath=''):
        super(sTOFL, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)
        self.x1 = 0.0

    def calc(self):
        """
        Calculates the takeoff field length for the following cases:
        
        * normal takeoff
        * OEI aborted takeoff
        * OEI continued takeoff
        
        Returns the balanced field length. 
        
        :Source: Flugzeugentwurf I Vorlesungsskript, V. Gollnick 
        """

        def thrustAtV(thrustTO, v):
            return thrustTO * (1 - v * 0.0015)
        mTOM = self.parent.mTOM.getValue()
        thrustTO = self.parent.engine.thrustTO.getValue()
        refArea = self.parent.wing.refArea.getValue()
        rhoAP = self.parent.atmosphere.rhoAP.getValue()
        cLTO = self.parent.cLTO.getValue()
        cD0 = self.parent.cD0.getValue()
        dCDTO = self.parent.wing.flap.dCDTO.getValue()
        dCDextendedLG = self.parent.landingGear.dCDextendedLG.getValue()
        dCDOEI = self.parent.engine.dCDOEI.getValue()
        oswald = self.parent.oswald.getValue()
        aspectRatio = self.parent.wing.aspectRatio.getValue()
        nEngine = self.parent.engine.nEngine.getValue()
        thrustTO = thrustTO * nEngine
        mu = 0.03
        g = 9.81
        qS = 0.5 * rhoAP * refArea
        x1 = 0.0
        x2 = 51.0
        x3 = 0.0
        x4 = 0.0
        x5 = 0.0
        nIter = 0.0
        vs = sqrt(2 * mTOM * g / (rhoAP * cLTO * refArea))
        v1 = vs
        vR = 1.04 * vs
        v2 = 1.13 * vs
        try:
            vs = vs.real
            v1 = v1.real
        except:
            pass
        while abs(x2 + x3 - x4 - x5) > 1.0 and nIter < 100.0 and (v1 < 1.13 * vs):
            thrust0 = thrustTO
            thrust1 = thrustAtV(thrustTO, v1)
            thrustR = thrustAtV(thrustTO, vR)
            thrust2 = thrustAtV(thrustTO, v2)
            thrust1OEI = thrust1 * (nEngine - 1.0) / nEngine
            thrustROEI = py2_div(thrustR * (nEngine - 1.0), nEngine)
            thrust2OEI = py2_div(thrust2 * (nEngine - 1.0), nEngine)
            cLTO1 = py2_div(cLTO, py2_pow(1.04, 2.0))
            cLTO2 = py2_div(cLTO, py2_pow(1.13, 2.0))
            cDTO = cD0 + dCDextendedLG + dCDTO + cLTO ** 2 / (pi * oswald * aspectRatio)
            cDTOOEI = cDTO + dCDOEI
            cDTO1 = cD0 + dCDextendedLG + dCDTO + cLTO1 ** 2 / (pi * oswald * aspectRatio)
            cDTOOEI1 = cDTO1 + dCDOEI
            cDTO2 = cD0 + dCDextendedLG + dCDTO + cLTO2 ** 2 / (pi * oswald * aspectRatio)
            cDTOOEI2 = cDTO2 + dCDOEI
            a0 = (thrust0 - mu * (mTOM * g)) / mTOM
            a1 = (thrust1 - mu * (mTOM * g - cLTO1 * qS * v1 ** 2) - cDTO1 * qS * v1 ** 2) / mTOM
            a1OEI = (thrust1OEI - mu * (mTOM * g - cLTO1 * qS * v1 ** 2) - cDTOOEI1 * qS * v1 ** 2) / mTOM
            aR = py2_div(thrustR - mu * (mTOM * g - cLTO1 * qS * vR ** 2) - cDTO1 * qS * vR ** 2, mTOM)
            aROEI = py2_div(thrustROEI - mu * (mTOM * g - cLTO1 * qS * vR ** 2) - cDTOOEI1 * qS * vR ** 2, mTOM)
            a2 = py2_div(thrust2 - mu * (mTOM * g - cLTO2 * qS * v2 ** 2) - cDTO2 * qS * v2 ** 2, mTOM)
            a2OEI = py2_div(thrust2OEI - mu * (mTOM * g - cLTO2 * qS * v2 ** 2) - cDTOOEI2 * qS * v2 ** 2, mTOM)
            x1 = v1 ** 2.0 / (2 * (0.3 * a0 + 0.7 * a1))
            vb = v1 + a1OEI * 4.0
            x2 = (vb ** 2 - v1 ** 2) / (2 * a1OEI)
            ab = 0.35 * g
            x3 = vb ** 2 / (2.0 * ab)
            x4 = py2_div(v2 ** 2 - v1 ** 2, 2.0 * (0.3 * a1OEI + 0.7 * a2OEI))
            gamma = py2_div(thrust2OEI, mTOM * g) - cDTOOEI2 / cLTO2
            Hs = 0.3048 * 35.0
            x5 = py2_div(Hs, gamma)
            v1 = v1 + 0.5
            nIter = nIter + 1
            try:
                vs = vs
                v1 = v1
            except:
                pass
        self.x1 = x1
        return _physics.balanced_field(mTOM, thrustTO, nEngine, qS, vs, vR, v2, cLTO, cD0 + dCDextendedLG + dCDTO, dCDOEI, oswald, aspectRatio)

    def calcRoskam(self):
        """
        Calculates the takeoff field length via the wingloading and the thrust to weight ratio

        :Source: Airplane Design Part I, J. Roskam, DARCorporation, 2005, Fourth Edition, p.98, eq. 3.7

        """
        corr = 2.34
        wsTO = self.parent.wsTO.getValue()
        cLTO = self.parent.cLTO.getValue()
        twTO = self.parent.twTO.getValue()
        return py2_div(corr * wsTO, cLTO * twTO)
import aerotess.corrected._software as _software
import aerotess.corrected._physics as _physics
