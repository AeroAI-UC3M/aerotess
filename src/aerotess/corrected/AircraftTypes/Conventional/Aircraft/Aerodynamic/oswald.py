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
from aerotess.corrected._py3exp_compat import py2_div
from aerotess.corrected.Handler.Parameter import parameter

class oswald(parameter):
    """
    The Oswald efficiency, similar to the span efficiency, is a correction factor that represents
    the change in drag with lift of a three dimensional wing or airplane, as compared with an ideal
    wing having the same aspect ratio and an elliptical lift distribution.

    :Unit: [ ]

    :Wiki: http://en.wikipedia.org/wiki/Oswald_efficiency_number
    """

    def __init__(self, value=0.9, unit='', parent='', cpacsPath=''):
        super(oswald, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        This calculation takes the theorectical Oswald efficency factor of the aircraft's wing and
        applies further corrections for:
        
        * the effect of the fuselage
        * the effect of the mach number
        * the effect of viscous drag depending on the zero lift drag
        
        Within the formula presented by Nita and Scholz there is also a correction for twist distributions of the wing. 
        As these are already included in the formula for the theoretical Oswald factor these are excluded here. 
        
        :Source: Estimating the oswald factor from basic aircraft geometrical parameters, M. Nita, D. Scholz, DLRK 2012, eq. 39-42
        :Source: Drag due to Lift: Concepts for Prediction and Reduction, I. Kroo, Annual Reviews Fluid Mechanics 33, 2001, p. 587-617
        """
        etheo = self.parent.wing.oswald.getValue()
        span = self.parent.wing.span.getValue()
        dfus = self.parent.fuselage.dfus.getValue()
        cD0 = self.parent.cD0.getValue()
        keF = 1 - 2 * (dfus / span) ** 2
        K = 0.38
        keCD0 = K * cD0 * 3.141592653589793 * self.parent.wing.aspectRatio.getValue()
        keM = 1.0
        ecorr = keM / (py2_div(1, etheo * keF) + keCD0)
        self.log.debug('OSWALD: etheo=%s, span=%s, dfus=%s, cD0=%s, oswald=%s' % (etheo, span, dfus, cD0, ecorr))
        if ecorr < 0.0 or ecorr > 1.0:
            ecorr = 0.9
            self.log.warning('Oswald factor of aircraft is out of bounds. Will be reset to %s.' % ecorr)
        return ecorr
import aerotess.corrected._physics as _physics
