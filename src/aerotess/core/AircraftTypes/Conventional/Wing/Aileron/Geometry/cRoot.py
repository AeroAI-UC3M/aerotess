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
from cmath import pi
from aerotess.core.Handler.Parameter import parameter
rad = py2_div(pi, 180.0)

class cRoot(parameter):
    """
    Calculates the root chord of the aileron (note: only one aileron is considered).

    :Unit: [m]

    :Source: 
    
    :Author: Lisanne van Veen
    """

    def __init__(self, value=0.0, unit='m', parent='', cpacsPath=''):
        super(cRoot, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        The reference area of the aileron and the span of the aileron could be used to calculate
        the value of the average chord length. Due to the linear taper ratio the average chord
        length is located in the middle. (cTip + cRoot)/2 = cAVG       
        The other relation between the root chord and the tip chord:  cTip = taperRatioAileron*cRoot.
        The abovementioned equations are then used to calculate cRoot en cTip.

        :Source: 
        """
        refAreaAileron = self.parent.refArea.getValue()
        spanAileron = self.parent.span.getValue()
        taperRatioAileron = self.parent.taperRatio.getValue()
        cAVGAileron = py2_div(refAreaAileron, spanAileron)
        cRootAileron = py2_div(2.0 * cAVGAileron, 1.0 + taperRatioAileron)
        return cRootAileron
