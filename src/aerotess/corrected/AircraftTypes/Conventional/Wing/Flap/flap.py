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
from aerotess.corrected.Handler.Component import component
from .Geometry.refArea import refArea
from .Geometry.avgChordInnerFlap import avgChordInnerFlap
from .Geometry.spanInnerFlap import spanInnerFlap
from .Geometry.refAreaInnerFlap import refAreaInnerFlap
from .Geometry.refAreaOuterFlap import refAreaOuterFlap
from .Geometry.avgChordOuterFlap import avgChordOuterFlap
from .Geometry.spanOuterFlap import spanOuterFlap
from .Aerodynamic.dCLmaxTO import dCLmaxTO
from .Aerodynamic.dCLmaxL import dCLmaxL
from .Aerodynamic.dCDTO import dCDTO
from .Aerodynamic.dCDL import dCDL
from aerotess.corrected.Lib.CPACS.Export.enums import WING_LOD

class flap(component):
    """
    Calculates the total flap area, and the span, area and average chord of the inner and outer flap.
    Assumes that each aircraft has two flaps and that both wings are symmetric.
    All equations are therefore applicable to one half of the wing.

    :Author: Lisanne van Veen
    """

    def __init__(self, wing, parent=None):
        if parent is None:
            parent = wing
        component.__init__(self, parent)
        self.wing = wing
        self.id = 'flap'
        self.level = 3
        self.refArea = refArea(parent=self)
        self.avgChordInnerFlap = avgChordInnerFlap(parent=self)
        self.spanInnerFlap = spanInnerFlap(parent=self)
        self.refAreaInnerFlap = refAreaInnerFlap(parent=self)
        self.refAreaOuterFlap = refAreaOuterFlap(parent=self)
        self.avgChordOuterFlap = avgChordOuterFlap(parent=self)
        self.spanOuterFlap = spanOuterFlap(parent=self)
        self.dCLmaxTO = dCLmaxTO(parent=self)
        self.dCLmaxL = dCLmaxL(parent=self)
        self.dCDTO = dCDTO(parent=self)
        self.dCDL = dCDL(parent=self)
        _physics.flap_inputs(self)

    def cpacsExport(self, CPACSObj):
        """
        this methods exports all parameters nested in the component. Nested Components will be called as well. 
        @param CPACSObj: the CPACS object holding the data for export
        """
        from aerotess.corrected.Lib.CPACS.Export.Wing.ControlSurface.Flap.Flap import createFlaps
        if self.wing.LoD.getValue() == WING_LOD.ADVDOUBLE or self.wing.LoD.getValue() == WING_LOD.SBW or self.wing.LoD.getValue() == WING_LOD.SBWStraight:
            createFlaps(parentWingCPACS=CPACSObj, parentWingAeroTESS=self.wing, myFlap=self, typeOfSeg=self.wing.LoD.getValue())
        super(flap, self).cpacsExport(CPACSObj)
import aerotess.corrected._physics as _physics
