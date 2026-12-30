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

class span(parameter):
    """
    Calculates the span of the elevator (note: only one elevator is considered).

    :Unit: [m]

    :Source: 
    
    :Author: Lisanne van Veen
    """

    def __init__(self, value=0.0, unit='m', parent='', cpacsPath=''):
        super(span, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        The function is a statistical relation obtained by analyzing data of large passenger aircraft.
        
        * spanWing 34.10 - 79.80 m 
        * spanHtp 12.45 - 30.37 m

        :Source: 
        """
        spanWing = self.parent.htp.aircraft.wing.span.getValue()
        spanHtp = self.parent.htp.span.getValue()
        rootYLocation = self.parent.rootYLocation.getValue()
        spanElevator = 1.258723898 * spanHtp + 0.06958364489 * spanWing - 5.253678847 - 0.005292512317 * spanHtp * spanWing
        if rootYLocation + py2_div(spanElevator, 2.0) > py2_div(spanHtp, 2.0):
            halfspanElevator = (py2_div(spanHtp, 2.0) - rootYLocation) * 0.95
        else:
            halfspanElevator = py2_div(spanElevator, 2.0) * 0.95
        return halfspanElevator
