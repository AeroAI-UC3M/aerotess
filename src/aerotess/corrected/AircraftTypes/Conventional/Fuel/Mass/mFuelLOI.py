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
from cmath import pi, exp
from aerotess.corrected.Handler.Parameter import parameter
rad = pi / 180.0

class mFuelLOI(parameter):
    """
    The fuel used in the reserve segment

    :Unit: [kg]
    """

    def __init__(self, value=0.0, unit='kg', parent='', cpacsPath=''):
        super(mFuelLOI, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the fuel mass used in the reserve segment. This is a simplified approach to the reserve fuel mass needed.
        It takes into account a climb from FL15 (1500ft) to cruise altitude and a cruise to alternate for 200nm

        :Source: adapted from DLR-LY-IL Performance Tool, J. Fuchte, 2011
        :Source: Getting to Grips with Aircraft Performance, N.N., Airbus, 2002, pp. 174

        .. todo::

           Currently there is no holding implemented in this method
        """
        distALT = 370000.0
        mFuelCLIMB = self.parent.aircraft.fuel.mFuelCLIMB.getValue()
        mFuelCR = self.parent.aircraft.fuel.mFuelCR.getValue()
        mFuelTO = self.parent.aircraft.fuel.mFuelTO.getValue()
        mFuelDESCENT = self.parent.aircraft.fuel.mFuelDESCENT.getValue()
        mFuelClimbAlternate = self.parent.aircraft.fuel.mFuelCLIMBAlternate.getValue()
        mFuelCRAlternate = self.parent.aircraft.fuel.mFuelALT.getValue()
        mFM = self.parent.aircraft.fuel.mFM.getValue()
        sfcCR = self.parent.aircraft.engine.sfcCR.getValue()
        q = self.parent.aircraft.atmosphere.qFL160.getValue()
        rhoT = self.parent.aircraft.atmosphere.rhoFL160.getValue()
        rhoB = self.parent.aircraft.atmosphere.rhoFL15.getValue()
        cD0 = self.parent.aircraft.cD0.getValue()
        oswald = self.parent.aircraft.oswald.getValue()
        cDMINoffset = self.parent.aircraft.wing.cDMINoffset.getValue()
        refArea = self.parent.aircraft.wing.refArea.getValue()
        aspectRatio = self.parent.aircraft.wing.aspectRatio.getValue()
        oEM = self.parent.aircraft.oEM.getValue()
        mPayload = self.parent.aircraft.payload.mPayload.getValue()
        massCurrent = oEM + mPayload + self.getValue()
        fuelAvailable = mFM - mFuelTO - mFuelCLIMB - mFuelDESCENT - mFuelCR - mFuelClimbAlternate - mFuelCRAlternate
        fuelResult = 0.0
        remainDist = distALT
        it = 10000
        self.log.debug('RESERVE FUELRESULT: %s' % fuelResult)
        self.log.debug('Calculating required fuel for loiter.')
        self.log.debug('Available fuel is %s' % fuelAvailable)
        t = 30 * 60
        sfcLoiter = 0.04
        sfcLoiter = sfcLoiter / 3600.0
        cLLoiter = massCurrent * 9.81 / (q * refArea)
        cDLoiter = cD0 + cLLoiter * cDMINoffset + py2_pow(cLLoiter, 2) / (pi * aspectRatio * oswald)
        mFuelLoiter = (oEM + mPayload) * (exp(t * sfcLoiter * 9.81 / (cLLoiter / cDLoiter)).real - 1)
        if mFuelLoiter < 0.0:
            self.log.warning('AeroTESS FUEL: Calculated %s is negative and will be reset to zero!' % self.longName)
            mFuelLoiter = 0.0
        return _physics.bounded_fuel(self, mFuelLoiter)
import aerotess.corrected._physics as _physics
