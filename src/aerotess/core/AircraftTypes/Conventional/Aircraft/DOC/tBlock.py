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

class tBlock(parameter):
    """
    The block time for the design mission
    
    :Unit: [h]
    """

    def __init__(self, value=0.0, unit='h', parent='', cpacsPath=''):
        super(tBlock, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calc(self):
        """
        Calculates the block time for the flight from engines *on* to engines *off*
        
        :Source: Civil Jet Aircraft Design, L.R. Jenkinson and P. Simpkin and D. Rhodes, Butterworth Heinemann, 1999,  p. 323
        :Author: Momchil Dimchev, TU Delft 
        """
        timeCLIMB = self.parent.timeCLIMB.getValue()
        timeCR = self.parent.timeCR.getValue()
        timeDESCENT = self.parent.timeDESCENT.getValue()
        timeCLIMB = py2_div(timeCLIMB, 3600.0)
        timeCR = py2_div(timeCR, 3600.0)
        timeDESCENT = py2_div(timeDESCENT, 3600.0)
        timeGM = 0.25
        timeAM = 0.1
        return timeGM + timeCLIMB + timeCR + timeDESCENT + timeAM
