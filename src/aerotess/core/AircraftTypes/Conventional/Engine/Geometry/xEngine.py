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
from cmath import pi, tan
from aerotess.core.Handler.Parameter import parameter
rad = py2_div(pi, 180.0)

class xEngine(parameter):
    """
    X-location of the engine inlet

    :Unit: [m]
    """

    def __init__(self, value=0.0, unit='m', parent='', cpacsPath=''):
        super(xEngine, self).__init__(value=value, unit=unit, doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)

    def calcChortAtEta(self, eta, phiLE, phiTE, cRoot, etaKink, span, yFuselage):
        """
        todo::
           This is a copy of the function in flap.py maybe need to shift this somewhere else
        """
        if eta <= py2_div(py2_div(yFuselage, span), 2.0):
            return cRoot
        elif eta <= etaKink:
            l = py2_div(span, 2.0) * eta - yFuselage
            cFront = py2_div(l, tan((90 - phiLE) * rad))
            return cRoot - cFront
        elif eta > etaKink and eta < 1.0:
            l1 = py2_div(span, 2.0) * eta - yFuselage
            l2 = py2_div(span, 2.0) * eta - py2_div(span, 2.0) * etaKink
            cFront = py2_div(l1, tan((90 - phiLE) * rad))
            cBack = py2_div(l2, tan((90 - phiTE) * rad))
            return cRoot - cFront + cBack
        else:
            self.log.warning('AeroTESS CHORD: Calculation of chord at eta location called for invalid eta: %s' % str(eta))
            raise ValueError

    def calc(self):
        """
        Calculates the X-location of the engine depending on the location value.
        If the location value of the engine is equal to 1, engine is wing mounted.
        else engine is fuselage mounted.
        """
        location = self.parent.location.getValue()
        if location == 1.0:
            return self.calcWingMount()
        else:
            return self.calcFuselageMount()

    def calcWingMount(self):
        """
        Calculates the X-location of the engine for the wing mounted engines from the engines diameter and the
        wing position. It is assumed that the engine is located underneath the wing.
        
        The calculation follows the picture from Stanfords online course, but does apply some simplifications: 
        
        * As location x/c is chosen to be -0.1; h/c is taken for the easy curve and therefore should be ~ -0.09
        * The end of the outer flow is chosen to be at 0.65% of overall engine length
        * As no curvature information for the nacelle is available h is parallel to the engine axis
        * values are relative to the leading edge of the wing 

        :Source: http://adg.stanford.edu/aa241/propulsion/engineplacement.html
        """
        yEngine = self.parent.yEngine.getValue()
        span = self.parent.aircraft.wing.span.getValue()
        eta = self.parent.aircraft.wing.etaEngine.getValue()
        phiLE = self.parent.aircraft.wing.phiLE.getValue()
        phiTE = self.parent.aircraft.wing.phiTE.getValue()
        cRoot = self.parent.aircraft.wing.cRoot.getValue()
        etaKink = self.parent.aircraft.wing.etaKink.getValue()
        yFuselage = self.parent.aircraft.wing.yFuselage.getValue()
        xRoot = self.parent.aircraft.wing.xRoot.getValue()
        l = yEngine - yFuselage
        cFront = py2_div(l, tan((90.0 - phiLE) * rad))
        dX = xRoot + cFront
        xOverC = -0.1
        c = self.calcChortAtEta(eta, phiLE, phiTE, cRoot, etaKink, span, yFuselage)
        lEngine = self.parent.lEngine.getValue()
        dX = dX + xOverC * c - 0.66 * lEngine
        return dX

    def calcFuselageMount(self):
        """
        Calculates the X-location of the engine for the fuselage mounted engines from the engine length and the
        cabin length.

        The engine will be placed so that it is as close as possible to the rear pressure bulkhead:
           * This enables a forward CoG position
           * If the pylon can be mounted near the bulkhead the weight impact should be low

        This calculation method assumes a turbine location at 66% engine length
        """
        lEngine = self.parent.lEngine.getValue()
        lCockpit = self.parent.aircraft.fuselage.lcockpit.getValue()
        lCabin = self.parent.aircraft.fuselage.lcabin.getValue()
        xRootFuselage = self.parent.aircraft.fuselage.xRoot.getValue()
        return xRootFuselage + lCockpit + lCabin - 0.66 * lEngine

    def calcFuselageMountEmpiric(self):
        """
        Calculates the X-location of the engine for the fuselage mounted engines from the engine length and the
        fuselage length.

        The calculation follows the picture from Stanfords online course, and taken similar to Fokker 100:

        * The end of the outer flow is chosen to be at 0.65% of overall engine length
        * The end of the outer cowl is assumed to be at 82% of the fuselage length.

        :Source: http://www.fokker-aircraft.info/f100general.htm
        :Source: http://adg.stanford.edu/aa241/propulsion/engineplacement.html
        """
        lEngine = self.parent.lEngine.getValue()
        lFuselage = self.parent.aircraft.fuselage.lfus.getValue()
        xRootFuselage = self.parent.aircraft.fuselage.xRoot.getValue()
        return 0.82 * lFuselage - 0.66 * lEngine + xRootFuselage
