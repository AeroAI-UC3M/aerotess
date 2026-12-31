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
from aerotess.corrected.Lib.CPACS.general import pointDistance

class taperRatio(parameter):
    """
    The taper ratio of the horizontal tailplane 
    
    :Unit: [ ]
    """

    def __init__(self, value=0.3, unit='', parent='', cpacsPath=''):
        super(taperRatio, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def cpacsImport(self, path='.\\cpacs.xml', TIXIHandle=None, TIGLHandle=None):
        """
        Overwrites the parameters cpacsImport method!
        Will get the value for taperRatio from CPACS via TIGL functions
        """
        from aerotess.corrected.Lib.TIXI.tixi import openTIXI, checkElement
        from aerotess.corrected.Lib.TIGL.tigl import openTIGL, getWingUpperPoint, getWingSegmentCount

        def calcRootLength(tiglHandle, wingIndex):
            """
            Calculates the length of the root section chord
            """
            x1, y1, z1 = getWingUpperPoint(tiglHandle, wingIndex, 1, 0, 0)
            x2, y2, z2 = getWingUpperPoint(tiglHandle, wingIndex, 1, 0, 1)
            return pointDistance(x1, y1, z1, x2, y2, z2)

        def calcTipLength(tiglHandle, wingIndex):
            """
            Calculates the length of the tip section chord
            """
            lastSegment = getWingSegmentCount(tiglHandle, wingIndex)
            x1, y1, z1 = getWingUpperPoint(tiglHandle, wingIndex, lastSegment, 1, 0)
            x2, y2, z2 = getWingUpperPoint(tiglHandle, wingIndex, lastSegment, 1, 1)
            return pointDistance(x1, y1, z1, x2, y2, z2)
        wingIndex = 2
        if not TIXIHandle:
            TIXIHandle = openTIXI(path)
        if not TIGLHandle:
            TIGLHandle = openTIGL(TIXIHandle, self.parent.aircraft.modelUID.getValue())
        if checkElement(TIXIHandle, '/cpacs/vehicles/aircraft/model/wings/wing[2]'):
            rootC = calcRootLength(TIGLHandle, wingIndex)
            tipC = calcTipLength(TIGLHandle, wingIndex)
            self.setValueFix(py2_div(tipC, rootC))
            self.importSuccess()
        else:
            self.importError()

    def calc(self):
        """
        Calculates the taper ratio of the horizontal tail depending on the location value.
        If the location value of the engine is equal to 1, configuration is conventional.
        else it is T-tail.
        """
        location = self.parent.location.getValue()
        if location == 1.0:
            self.calc = self.calcConventional
        else:
            self.calc = self.calcTtail

    def calcTtail(self):
        """
        Calculates the taper of the horizontal tail in order to have adequate area for a fixed root chord length.
        """
        cRoot = self.parent.cRoot.getValue()
        span = self.parent.span.getValue()
        refArea = self.parent.refArea.getValue()
        refArea * 2 / (cRoot * span) - 1
        return refArea * 2 / (cRoot * span) - 1

    def calcConventional(self):
        """
        .. todo:: 
           
           calc taperRatio: implement 
        """
        return 0.3
