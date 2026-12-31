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

class mNoseGear(parameter):
    """
    The mass of the nose gear.

    Please see main gear documentation for further details

    :Unit: [kg]
    """

    def __init__(self, value=0.0, unit='kg', parent='', cpacsPath=''):
        super(mNoseGear, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        calculates the Nose Landing Gear Mass

        :Source: E. Torenbeek, Synthesis of subsonic airplane design, Delft University Press, 1982, p. 282, Eq. 8-17 & Tab. 8-6.
        """
        mTOM = self.parent.aircraft.mTOM.getValue()
        a = 9.1
        b = 0.082
        c = 0.0
        d = 2.97 * 10.0 ** (-6.0)
        if self.parent.aircraft.wing.location.getValue():
            kFW = 1.08
        else:
            kFW = 1.0
        mNoseGear = kFW * (a + b * py2_pow(mTOM, 0.75) + c * mTOM + d * py2_pow(mTOM, 1.5))
        return _physics.gear_mass(self, _physics.NOSE_SHARE)
import aerotess.corrected._physics as _physics
