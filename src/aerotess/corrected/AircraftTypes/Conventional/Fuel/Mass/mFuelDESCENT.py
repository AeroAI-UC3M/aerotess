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
from math import pi
from aerotess.corrected.Handler.Parameter import parameter
rad = pi / 180.0

class mFuelDESCENT(parameter):
    """
    The fuel used in the descent segment

    :Unit: [kg]
    """

    def __init__(self, value=0.0, unit='kg', parent='', cpacsPath=''):
        super(mFuelDESCENT, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the fuel mass for the descent segment.

        The descent segment is initialized at cruise altitude and continues down to FL15 (1500ft). Masses and atmosphere
        data at these locations are taken into account. Equilibrium of forces is then applied to find the necessary thrust
        and calculate the needed fuel mass.

        :Source: adapted from DLR-LY-IL Performance Tool, J. Fuchte, 2011
        :Source: Getting to Grips with Aircraft Performance, N.N., Airbus, 2002, pp. 159
        """
        rhoT = self.parent.aircraft.atmosphere.rhoCR.getValue()
        rhoB = self.parent.aircraft.atmosphere.rhoFL15.getValue()
        sigmaB = self.parent.aircraft.atmosphere.sigmaFL15.getValue()
        tasT = self.parent.aircraft.atmosphere.TASCR.getValue()
        IAS = self.parent.aircraft.IASDESCENT.getValue()
        time = self.parent.aircraft.timeDESCENT.getValue()
        cD0 = self.parent.aircraft.cD0.getValue()
        oswald = self.parent.aircraft.oswald.getValue()
        cDMINoffset = self.parent.aircraft.wing.cDMINoffset.getValue()
        refArea = self.parent.aircraft.wing.refArea.getValue()
        aspectRatio = self.parent.aircraft.wing.aspectRatio.getValue()
        SFCLoi = self.parent.aircraft.engine.sfcLOI.getValue()
        oEM = self.parent.aircraft.oEM.getValue()
        mPayload = self.parent.aircraft.payload.mPayload.getValue()
        mFuelDESCENT = self.getValue()
        mFuelCLIMB = self.parent.aircraft.fuel.mFuelCLIMB.getValue()
        mFuelCR = self.parent.aircraft.fuel.mFuelCR.getValue()
        mFuelTO = self.parent.aircraft.fuel.mFuelTO.getValue()
        mFM = self.parent.aircraft.fuel.mFM.getValue()
        m = oEM + mPayload + mFM - mFuelTO - mFuelCLIMB - mFuelCR - mFuelDESCENT
        if m < oEM + mPayload:
            m = oEM + mPayload
        tasB = _physics.tas(IAS, sigmaB)
        self.log.debug('mFuelDESCENT calculation')
        self.log.debug('\trhoT=%s; rhoB=%s' % (rhoT, rhoB))
        self.log.debug('\ttasT=%s; tasB=%s' % (tasT, tasB))
        self.log.debug('\trefArea=%s; aspectRatio=%s, oswald=%s, m=%s' % (refArea, aspectRatio, oswald, m))
        self.log.debug('FuelDESCENT: oEM=%s, mPayload=%s, mFuelCR=%s, mFuelTO=%s, mFuelCLIMB=%s' % (oEM, mPayload, mFuelCR, mFuelTO, mFuelCLIMB))
        if rhoT != 0.0 and rhoB != 0.0 and (tasT != 0.0) and (tasB != 0.0) and (refArea != 0.0) and (aspectRatio != 0.0) and (oswald != 0.0):
            cLT = (m + mFuelDESCENT) * 9.81 / (0.5 * rhoT * tasT ** 2 * refArea)
            cLB = m * 9.81 / (0.5 * rhoB * tasB ** 2 * refArea)
            cDT = cD0 + cLT * cDMINoffset + py2_pow(cLT, 2) / (pi * aspectRatio * oswald)
            cDB = cD0 + cLB * cDMINoffset + cLB ** 2 / (pi * aspectRatio * oswald)
            dragT = 0.5 * rhoT * tasT ** 2 * refArea * cDT
            dragB = 0.5 * rhoB * tasB ** 2 * refArea * cDB
            thrT = dragT
            thrB = dragB
            mFuel = time / 3600.0 * (thrT + thrB) / 2.0 * SFCLoi
            if mFuel < 0.0:
                self.log.warning('AeroTESS FUEL: Calculated %s is negative and will be reset to zero!' % self.longName)
                mFuel = 0.0
            return _physics.bounded_fuel(self, mFuel)
import aerotess.corrected._physics as _physics
