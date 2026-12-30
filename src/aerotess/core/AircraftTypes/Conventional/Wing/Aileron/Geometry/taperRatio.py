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

class taperRatio(parameter):
    """
    Calculates the taper ratio of the aileron (note: only one aileron is considered).

    :Unit: [-]

    :Source: 
    
    :Author: Lisanne van Veen
    """

    def __init__(self, value=0.0, unit='', parent='', cpacsPath=''):
        super(taperRatio, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Sets the taperRatio of the aileron equal to the average value obtained from 
        aileron data that is measured.
        In case that the wing taper ratio is higher than 0.5, this taper ratio is used for the aileron.       

        :Source: 
        """
        taperRatioWing = self.parent.wing.taperRatio.getValue()
        if taperRatioWing < 0.5:
            taperRatioAileron = 0.72
        else:
            taperRatioAileron = taperRatioWing
        return taperRatioAileron
