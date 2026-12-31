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
from aerotess.corrected.Handler.Parameter import parameter

class mLandingGear(parameter):
    """
    The landing gear mass definition equals the Airbus weight chapter 15. 
    The landing gear mass includes all landing gears (nose, center and wing landing gears). 
    The formula below is only valid for aircraft having no or one center landing gear. 
    The mass definition is broken down as follows:
    
    * structure (incl. main structure, front and rear pintle pins, upper and lower cardan pins, shock absorber, lock and retraction actuators, fluids in actuators)
    * wheels, brakes and tires
    * miscellaneous (brake system equipment, uplock box, system hydraulic fluids, torque link damper, tachometer, kneeling system equipment, remote data concentrators)
    
    The main differences between the DIN 9020 (which is normally used within LTH) 
    and the Airbus definition is that the wing/fuselage attachment fittings 
    are accounted within the wing/fuselage chapter according to the Airbus definition, but 
    are accounted with the landing gear according to DIN 9020.
    
    For the Fokker F 100 the landing gear weight is ~17% lighter according to 
    the Airbus definition compared with the DIN 9020 definition.

    .. note:: The above classification is only applicable to the calcLTH method. Currently, the nose gear mass is calculated
       from Torenbeek's method and hence is separated from this node.

    :Unit: [kg]
    """

    def __init__(self, value=0.0, unit='kg', parent='', cpacsPath=''):
        super(mLandingGear, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        calculates the Landing Gear Mass

        :Source: E. Torenbeek, Synthesis of subsonic airplane design, Delft University Press, 1982, p. 282, Eq. 8-17 & Tab. 8-6.
        """
        mTOM = self.parent.aircraft.mTOM.getValue()
        a = 18.1
        b = 0.131
        c = 0.019
        d = 2.23 * 10.0 ** (-5.0)
        if self.parent.aircraft.wing.location.getValue():
            kFW = 1.08
        else:
            kFW = 1.0
        mMainGear = kFW * (a + b * py2_pow(mTOM, 0.75) + c * mTOM + d * py2_pow(mTOM, 1.5))
        return _physics.gear_mass(self, 1.0 - _physics.NOSE_SHARE)

    def calcLTH(self):
        """
        calculates the Landing Gear Mass
        
        :Source: LTH UL-442.0(T).
        """
        self.setDeviation(0.074)
        mLM = self.parent.aircraft.mLM.getValue()
        return 1.8 * py2_pow(10, -3) * py2_pow(mLM, 1.278)

    def calcDorbathPraktikum(self):
        """
        calculates the Landing Gear Mass
        
        :Source: Improvements on a Very Simple Preliminary Aircraft Design Model, F. Dorbath, Airbus FPO, 2008, p.150
        """
        mTOM = self.parent.aircraft.mTOM.getValue()
        return 2e-09 * py2_pow(mTOM, 2) + 0.04 * mTOM
import aerotess.corrected._physics as _physics
