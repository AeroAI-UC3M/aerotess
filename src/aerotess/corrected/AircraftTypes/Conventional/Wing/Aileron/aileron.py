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
from .Geometry.span import span
from .Geometry.tipYLocation import tipYLocation
from .Geometry.cRoot import cRoot
from .Geometry.cTip import cTip
from .Geometry.taperRatio import taperRatio
from aerotess.corrected.Lib.CPACS.Export.enums import WING_LOD

class aileron(component):
    """
    Calculates the area, span, spanwise tip location, root chord and tip chord of the aileron.
    The outcome of the calculations is valid for one aileron. 
    Assumes that both ailerons are symmetric.     

    :Author: Lisanne van Veen
    """

    def __init__(self, wing, parent=None):
        if parent is None:
            parent = wing
        component.__init__(self, parent)
        self.wing = wing
        self.id = 'aileron'
        self.level = 3
        self.refArea = refArea(parent=self)
        self.span = span(parent=self)
        self.tipYLocation = tipYLocation(parent=self)
        self.cRoot = cRoot(parent=self)
        self.cTip = cTip(parent=self)
        self.taperRatio = taperRatio(parent=self)

    def cpacsExport(self, CPACSObj):
        """
        this methods exports all parameters nested in the component. Nested Components will be called as well. 
        @param CPACSObj: the CPACS object holding the data for export
        """
        from aerotess.corrected.Lib.CPACS.Export.Wing.ControlSurface.Aileron.aileron import createAileron
        if self.wing.LoD.getValue() == WING_LOD.ADVDOUBLE or self.wing.LoD.getValue() == WING_LOD.SBW or self.wing.LoD.getValue() == WING_LOD.SBWStraight:
            createAileron(CPACSObj, self.wing, self)
        super(aileron, self).cpacsExport(CPACSObj)
