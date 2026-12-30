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
from aerotess.core._py3exp_compat import py2_div
from aerotess.core.Handler.Parameter import parameter

class posCoG(parameter):
    """
    The x position of the center of gravity of the aircraft
    
    :Unit: [m]
    """

    def __init__(self, value=0.0, unit='', parent='', cpacsPath=''):
        super(posCoG, self).__init__(value=value, unit='m', doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the x location for the overall center of gravity for the aircraft
        """
        mTOM = self.parent.mTOM.getValue()
        pylonM = self.parent.pylon.mPylon.getValue()
        systemsM = self.parent.systems.mSystems.getValue()
        landingGearM = self.parent.landingGear.mLandingGear.getValue()
        wingxMAC = self.parent.wing.xMAC.getValue()
        wingcMAC = self.parent.wing.cMAC.getValue()
        Me = self.parent.engine.posCoG.getValue() * self.parent.engine.mEngine.getValue()
        Mw = self.parent.wing.posCoG.getValue() * self.parent.wing.mWing.getValue()
        Mhtp = self.parent.htp.posCoG.getValue() * self.parent.htp.mHtp.getValue()
        Mvtp = self.parent.vtp.posCoG.getValue() * self.parent.vtp.mVtp.getValue()
        Mf = self.parent.fuselage.posCoG.getValue() * self.parent.fuselage.mFuselage.getValue()
        Msys = self.parent.systems.posCoG.getValue() * self.parent.systems.mSystems.getValue()
        MoEM = self.parent.posCoGOEM.getValue() * self.parent.oEM.getValue()
        Mfuel = self.parent.wing.posCoG.getValue() * self.parent.fuel.mFM.getValue()
        MPL = self.parent.payload.posCoG.getValue() * self.parent.payload.mPayload.getValue()
        MOIM = self.parent.fuselage.posCoG.getValue() * self.parent.oIM.getValue()
        absPos = py2_div(Me + Mw + Mhtp + Mvtp + Mf + Mfuel + MPL + MOIM + Msys, mTOM - pylonM - landingGearM)
        relPos = py2_div(absPos - wingxMAC, wingcMAC)
        return absPos
