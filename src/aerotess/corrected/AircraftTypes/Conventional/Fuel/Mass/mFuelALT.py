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
from cmath import pi, cos, sin, exp
from aerotess.corrected.Handler.Parameter import parameter
rad = pi / 180.0

class mFuelALT(parameter):
    """
    The fuel used in the reserve segment

    :Unit: [kg]
    """

    def __init__(self, value=0.0, unit='kg', parent='', cpacsPath=''):
        super(mFuelALT, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Choosing the calculation method.
        :return:
        """
        return _physics.bounded_fuel(self, self.calcFuchte())

    def calcFuchte(self):
        """
        Calculates the fuel mass used in the reserve segment. This is a simplified approach to the reserve fuel mass needed.
        It takes into account a cruise to alternate for 200nm

        :Source: adapted from DLR-LY-IL Performance Tool, J. Fuchte, 2011
        :Source: Getting to Grips with Aircraft Performance, N.N., Airbus, 2002, pp. 174

        """
        distALT = 370000.0
        mFuelCLIMB = self.parent.aircraft.fuel.mFuelCLIMB.getValue()
        mFuelCR = self.parent.aircraft.fuel.mFuelCR.getValue()
        mFuelTO = self.parent.aircraft.fuel.mFuelTO.getValue()
        mFuelDESCENT = self.parent.aircraft.fuel.mFuelDESCENT.getValue()
        mFuelClimbAlternate = self.parent.aircraft.fuel.mFuelCLIMBAlternate.getValue()
        mFM = self.parent.aircraft.fuel.mFM.getValue()
        sfcCR = self.parent.aircraft.engine.sfcCR.getValue()
        q = self.parent.aircraft.atmosphere.qFL160.getValue()
        cD0 = self.parent.aircraft.cD0.getValue()
        oswald = self.parent.aircraft.oswald.getValue()
        cDMINoffset = self.parent.aircraft.wing.cDMINoffset.getValue()
        refArea = self.parent.aircraft.wing.refArea.getValue()
        aspectRatio = self.parent.aircraft.wing.aspectRatio.getValue()
        oEM = self.parent.aircraft.oEM.getValue()
        mPayload = self.parent.aircraft.payload.mPayload.getValue()
        tasT = self.parent.aircraft.atmosphere.TASFL160.getValue()
        fuelAvailable = mFM - mFuelTO - mFuelCLIMB - mFuelDESCENT - mFuelCR - mFuelClimbAlternate
        massCurrent = oEM + mPayload + fuelAvailable
        fuelResult = 0.0
        remainDist = distALT
        it = 10000
        try:
            while remainDist >= 0.0 and q != 0.0 and (oswald != 0.0) and (refArea != 0.0) and (aspectRatio != 0.0) and (fuelAvailable > 0.0) and (massCurrent > 0.0) and (sfcCR > 0.0) and (tasT != 0):
                cLCurrent = massCurrent * 9.81 / (q * refArea)
                cDCurrent = cD0 + cLCurrent * cDMINoffset + py2_pow(cLCurrent, 2) / (pi * aspectRatio * oswald)
                thrustReq = cDCurrent * q * refArea
                timeSeg = py2_div(it, tasT)
                fuelSeg = timeSeg / 3600.0 * thrustReq * sfcCR
                massCurrent = massCurrent - fuelSeg
                remainDist = remainDist - it
                fuelAvailable = fuelAvailable - fuelSeg
                fuelResult = fuelResult + fuelSeg
        except Exception as e:
            self.log.debug('EXCEPTION: %s' % e)
        return fuelResult

    def calcBackwards(self):
        """
        Calculates the fuel mass used in the reserve segment.
        This is a simplified approach to the reserve fuel mass needed using brequet equation.
        It takes into account a cruise to alternate for 200nm

        """
        distALT = 370000.0
        mFuelLoiter = self.parent.aircraft.fuel.mFuelLOI.getValue()
        sfcCR = self.parent.aircraft.engine.sfcCR.getValue()
        q = self.parent.aircraft.atmosphere.qFL160.getValue()
        cD0 = self.parent.aircraft.cD0.getValue()
        oswald = self.parent.aircraft.oswald.getValue()
        cDMINoffset = self.parent.aircraft.wing.cDMINoffset.getValue()
        refArea = self.parent.aircraft.wing.refArea.getValue()
        aspectRatio = self.parent.aircraft.wing.aspectRatio.getValue()
        oEM = self.parent.aircraft.oEM.getValue()
        mPayload = self.parent.aircraft.payload.mPayload.getValue()
        massCurrent = oEM + mPayload + mFuelLoiter + self.getValue()
        finalMass = oEM + mPayload + mFuelLoiter
        fuelResult = 0.0
        remainDist = distALT
        tasT = self.parent.aircraft.atmosphere.TASFL160.getValue()
        it = 10000
        try:
            while remainDist >= 0.0 and q != 0.0 and (oswald != 0.0) and (refArea != 0.0) and (aspectRatio != 0.0) and (massCurrent > 0.0) and (sfcCR > 0.0) and (tasT != 0):
                cLCurrent = py2_div(massCurrent * 9.81, q * refArea)
                cDCurrent = cD0 + cLCurrent * cDMINoffset + py2_div(py2_pow(cLCurrent, 2), pi * aspectRatio * oswald)
                thrustReq = cDCurrent * q * refArea
                timeSeg = py2_div(it, tasT)
                fuelSeg = py2_div(timeSeg, 3600.0) * thrustReq * sfcCR
                massCurrent = massCurrent - fuelSeg
                if massCurrent < finalMass:
                    massCurrent = finalMass
                remainDist = remainDist - it
                fuelResult = fuelResult + fuelSeg
        except Exception as e:
            self.log.debug('EXCEPTION: %s' % e)
        return fuelResult
import aerotess.corrected._physics as _physics
