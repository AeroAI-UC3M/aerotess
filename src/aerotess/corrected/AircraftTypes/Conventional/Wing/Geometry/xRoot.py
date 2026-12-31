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

class xRoot(parameter):
    """
    The x position of the root front position in absolute coordinates 
    
    :Unit: [m]
    """
    initial = 0.0

    def __init__(self, value=0.0, unit='m', parent='', cpacsPath=''):
        super(xRoot, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def cpacsImport(self, path='.\\cpacs.xml', TIXIHandle=None, TIGLHandle=None):
        """
        Retrieves the xRoot coordinate from TIGL. It will go for the main wing. The first sections x coordinate is read at eta and chord
        equal 0.
        """
        from aerotess.corrected.Lib.TIXI.tixi import openTIXI, checkElement
        from aerotess.corrected.Lib.TIGL.tigl import openTIGL, getWingUpperPoint
        wingIndex = 1
        if not TIXIHandle:
            TIXIHandle = openTIXI(path)
        if not TIGLHandle:
            TIGLHandle = openTIGL(TIXIHandle, self.parent.aircraft.modelUID.getValue())
        if checkElement(TIXIHandle, '/cpacs/vehicles/aircraft/model/wings/wing'):
            x1, y1, z1 = getWingUpperPoint(TIGLHandle, wingIndex, 1, 0, 0)
            self.setValueFix(x1)
            self.importSuccess()
        else:
            self.importError()

    def calc(self):
        self.calc = self.calcCoG
        return self.calc()

    def calcByStaticMargin(self):
        """
        Tries to find the correct wing location.

        Method looks for a wing location so that there is a static margin of .05
        """
        lFus = self.parent.aircraft.fuselage.lfus.getValue()
        if lFus == 0.0:
            return 0.0
        elif lFus != 0.0 and self.initial == 0.0:
            self.initial = 1.0
            return 0.2 * lFus
        elif self.getValue() > lFus or self.getValue() < 0.0:
            self.log.warning('AeroTESS CALC: Wing root extends fuselage length or has become negative. Reset to 20%')
            return 0.2 * lFus
        else:
            posNP = self.parent.aircraft.posNP.getValue()
            posCG = self.parent.aircraft.posCoGMAX.getValue()
            cMAC = self.parent.cMAC.getValue()
            stability_margin = py2_div(posNP - posCG, cMAC)
            try:
                stability_margin = stability_margin.real
            except:
                pass
            if stability_margin < 0.05:
                if stability_margin < -2.0:
                    return self.getValue() + cMAC
                return self.getValue() + 0.005 * cMAC
            elif stability_margin > 0.06:
                if stability_margin > 2.0:
                    return self.getValue() - cMAC
                return self.getValue() - 0.005 * cMAC
            else:
                return self.getValue()

    def calcCoG(self):
        """
        Calculates the Wing Mean Aerodynamic Chord's x Location (tip)
        locates the wing so that CoG is at 30% MAC
        """
        lFus = self.parent.aircraft.fuselage.lfus.getValue()
        if lFus == 0.0:
            return 0.0
        elif lFus != 0.0 and self.initial == 0.0:
            self.initial = 1.0
            return 0.2 * lFus
        elif self.getValue() > lFus or self.getValue() < 0.0:
            self.log.warning('AeroTESS CALC: Wing root extends fuselage length or has become negative. Reset to 20%')
            return 0.2 * lFus
        else:
            posCG = self.parent.aircraft.posCoGMAX.getValue()
            cMAC = self.parent.cMAC.getValue()
            xMAC = self.parent.xMAC.getValue()
            mac_margin = (posCG - xMAC) / cMAC
            if mac_margin > _physics.CG_TARGET:
                return self.getValue() + (mac_margin - _physics.CG_TARGET) * cMAC * 0.05
            elif mac_margin < 0.3:
                return self.getValue() - (0.3 - mac_margin) * cMAC * 0.05
            else:
                return self.getValue()
import aerotess.corrected._physics as _physics
