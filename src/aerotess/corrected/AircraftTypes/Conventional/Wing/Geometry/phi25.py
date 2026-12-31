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
from aerotess.corrected._py3exp_compat import py2_div, py2_pow
from math import sqrt, pi, asin
from aerotess.corrected.Handler.Parameter import parameter
rad = pi / 180.0

class phi25(parameter):
    """
    The angle of sweep which characterizes a swept wing is 
    conventionally measured along the 25% chord line. If 
    the 25% chord line varies in sweep angle, the leading edge is used; 
    if that varies, the sweep is expressed in sections (e.g., 25 degrees 
    from 0 to 50% span, 15 degrees from 50% to wingtip).
    
    :Unit: [deg]
    :Wiki: http://en.wikipedia.org/wiki/Swept_wing
    """

    def __init__(self, value=0.0, unit='deg', parent='', cpacsPath=''):
        super(phi25, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def cpacsImport(self, path='.\\cpacs.xml', TIXIHandle=None, TIGLHandle=None):
        """
        Imports the quarter chord sweep angle of the wing from TIGL. It takes the wing's first and last section and reads
        y and y coordinates and from these calculates the wing sweep. 
        """
        from aerotess.corrected.Lib.TIXI.tixi import openTIXI, checkElement
        from aerotess.corrected.Lib.TIGL.tigl import openTIGL, getWingSegmentCount, getWingUpperPoint
        wingIndex = 1
        if not TIXIHandle:
            TIXIHandle = openTIXI(path)
        if not TIGLHandle:
            TIGLHandle = openTIGL(TIXIHandle, self.parent.aircraft.modelUID.getValue())
        lastSeg = getWingSegmentCount(TIGLHandle, wingIndex)
        if checkElement(TIXIHandle, '/cpacs/vehicles/aircraft/model/wings/wing'):
            x1, y1, z1 = getWingUpperPoint(TIGLHandle, wingIndex, 2, 0.0, 0.25)
            x2, y2, z2 = getWingUpperPoint(TIGLHandle, wingIndex, lastSeg, 1.0, 0.25)
            h = sqrt(py2_pow(x2 - x1, 2) + py2_pow(y2 - y1, 2))
            self.setValueFix(py2_div(asin(py2_div(x2 - x1, h)), rad))
        else:
            self.importError()

    def calc(self):
        """
        Calculates the quarter chord sweep from the cruise mach number, the rhickness ratio and the design lift coefficient
        
        :Source: Civil Jet Aircraft Design, L.R. Jenkinson and P. Simpkin and D. Rhodes, Butterworth Heinemann, 1999, p. 116
        """
        machCR = self.parent.aircraft.machCR.getValue()
        cLCR = self.parent.aircraft.cLCR.getValue()
        tcAVG = self.parent.tcAVG.getValue()
        try:
            if machCR + 1.387 * tcAVG > 0.1195 - 0.18 * cLCR + 0.877:
                self.log.debug('Calculating a new wing sweep from (machCR, cLCR, tcAVG): (%s, %s, %s)' % (machCR, cLCR, tcAVG))
                phi = py2_pow((machCR - (0.1195 - 0.18 * cLCR) - 0.877 + 1.387 * tcAVG) / (0.431 * 10 ** (-4)), 0.5)
                if phi < 0 or phi >= 90:
                    phi = 45.0
                    self.log.debug('Wing sweep is not between 0 and 90 degrees. Resetting it back to %s degrees.' % phi)
                return phi
            else:
                self.log.debug('Not calculating a new wing sweep because: machCR = %s <= %s' % (machCR, 0.1195 - 0.18 * cLCR - 0.877 + 1.387 * tcAVG))
        except Exception as e:
            self.log.debug('EXCEPTION: %s' % e)
            exit()
