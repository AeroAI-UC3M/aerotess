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
from aerotess.corrected._py3exp_compat import py2_pow
from cmath import pi, sin, cos
from aerotess.corrected.Handler.Parameter import parameter
rad = pi / 180.0

class mFuelCLIMBAlternate(parameter):
    """
    The fuel used in the climb segment

    :Unit: [kg]
    """

    def __init__(self, value=0.0, unit='kg', parent='', cpacsPath=''):
        super(mFuelCLIMBAlternate, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the fuel mass for the climb segment. This is a simplified version of Joerg Fuchte's implementation.

        The climb segment is initialized at FL15 (1500ft) and continues up the cruise altitude. Masses and atmosphere
        data at these locations are taken into account. Equilibrium of forces is then applied to find the necessary thrust
        and calculate the needed fuel mass. Currently the SFC for the climb phase is only guess work

        :Source: adapted from DLR-LY-IL Performance Tool, J. Fuchte, 2011
        :Source: Getting to Grips with Aircraft Performance, N.N., Airbus, 2002, pp. 149

        .. todo::

           Urgently need SFC for climb
        """
        rhoT = self.parent.aircraft.atmosphere.rhoFL160.getValue()
        rhoB = self.parent.aircraft.atmosphere.rhoFL15.getValue()
        sigmaT = self.parent.aircraft.atmosphere.sigmaFL160.getValue()
        sigmaB = self.parent.aircraft.atmosphere.sigmaFL15.getValue()
        IAS = self.parent.aircraft.IASCLIMB.getValue()
        time = self.parent.aircraft.timeCLIMBAlternate.getValue()
        gamma = self.parent.aircraft.gammaCLIMB.getValue()
        cD0 = self.parent.aircraft.cD0.getValue()
        oswald = self.parent.aircraft.oswald.getValue()
        cDMINoffset = self.parent.aircraft.wing.cDMINoffset.getValue()
        refArea = self.parent.aircraft.wing.refArea.getValue()
        aspectRatio = self.parent.aircraft.wing.aspectRatio.getValue()
        sfcCLIMB = self.parent.aircraft.engine.sfcCLIMB.getValue()
        oEM = self.parent.aircraft.oEM.getValue()
        mPayload = self.parent.aircraft.payload.mPayload.getValue()
        mFuelM = self.parent.mFM.getValue()
        mFuelTO = self.parent.mFuelTO.getValue()
        mFuelCLIMB = self.parent.mFuelCLIMB.getValue()
        mFuelCR = self.parent.mFuelCR.getValue()
        mFuelDESCENT = self.parent.mFuelDESCENT.getValue()
        mFuelCLIMBAlt = self.getValue()
        mB = oEM + mPayload + mFuelM - mFuelTO - mFuelCLIMB - mFuelCR - mFuelDESCENT
        mT = oEM + mPayload + mFuelM - mFuelTO - mFuelCLIMB - mFuelCR - mFuelDESCENT - mFuelCLIMBAlt
        if mB < oEM + mPayload:
            mB = oEM + mPayload
        if mT < oEM + mPayload:
            mT = oEM + mPayload
        tasB = _physics.tas(IAS, sigmaB)
        tasT = _physics.tas(IAS, sigmaT)
        if rhoT != 0.0 and rhoB != 0.0 and (tasT != 0.0) and (tasB != 0.0) and (refArea != 0.0) and (aspectRatio != 0.0) and (oswald != 0.0):
            cLT = mT * 9.81 / (0.5 * rhoT * tasT ** 2 * refArea) * cos(gamma * rad).real
            cLB = mB * 9.81 / (0.5 * rhoB * tasB ** 2 * refArea) * cos(gamma * rad).real
            cDT = cD0 + cLT * cDMINoffset + py2_pow(cLT, 2) / (pi * aspectRatio * oswald)
            cDB = cD0 + cLB * cDMINoffset + py2_pow(cLB, 2) / (pi * aspectRatio * oswald)
            dragT = 0.5 * rhoT * tasT ** 2 * refArea * cDT
            dragB = 0.5 * rhoB * tasB ** 2 * refArea * cDB
            thrT = dragT + mT * sin(gamma * rad).real * 9.81
            thrB = dragB + mB * sin(gamma * rad).real * 9.81
            mFuel = time / 3600.0 * (thrT + thrB) / 2.0 * sfcCLIMB
            if mFuel < 0.0:
                self.log.warning('AeroTESS FUEL: Calculated %s is negative and will be reset to zero!' % self.longName)
                mFuel = 0.0
            return _physics.bounded_fuel(self, mFuel)
import aerotess.corrected._physics as _physics
