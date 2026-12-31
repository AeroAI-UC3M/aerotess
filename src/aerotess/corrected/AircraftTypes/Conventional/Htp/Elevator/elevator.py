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
from aerotess.corrected._py3exp_compat import py2_mod
from aerotess.corrected.Handler.Component import component
from .Geometry.refArea import refArea
from .Geometry.rootYLocation import rootYLocation
from .Geometry.span import span
from .Geometry.cRoot import cRoot
from .Geometry.cTip import cTip

class elevator(component):
    """
    Calculates the area, span, spanwise root location, root chord and tip chord of the elevator.
    The outcome of the calculations is valid for one elevator. 
    Assumes that both elevators are symmetric. 

    :Author: Lisanne van Veen
    """

    def __init__(self, htp, parent=None):
        if parent is None:
            parent = htp
        component.__init__(self, parent)
        self.htp = htp
        self.id = 'elevator'
        self.level = 3
        self.refArea = refArea(parent=self)
        self.rootYLocation = rootYLocation(parent=self)
        self.span = span(parent=self)
        self.cRoot = cRoot(parent=self)
        self.cTip = cTip(parent=self)

    def cpacsExport(self, CPACSObj):
        """
        this methods exports all parameters nested in the component. Nested Components will be called as well. 
        @param CPACSObj: the CPACS object holding the data for export
        """
        from aerotess.corrected.Lib.CPACS.Export.HTP.ControlSurface.Elevator.elevator import createElevator, createStabilizer
        try:
            _software.require('D30', _software.tail_exported(self.htp), py2_mod('the HTP %s has no exported geometry (level of detail other than 1)', self.htp.id), element=py2_mod('elevator of %s', self.htp.id))
            createElevator(CPACSObj, self.htp, self)
        except (ZeroDivisionError, _software.ExportSkip) as e:
            self.log.warning('AeroTESS EXPORT: Elevator for HTP could not be created due to "%s"!', e)
        try:
            _software.require('D30', _software.tail_exported(self.htp), py2_mod('the HTP %s has no exported geometry (level of detail other than 1)', self.htp.id), element=py2_mod('stabilizer of %s', self.htp.id))
            createStabilizer(CPACSObj, self.htp, self)
        except (ZeroDivisionError, _software.ExportSkip) as e:
            self.log.warning('AeroTESS EXPORT: Stabilizer for HTP could not be created due to "%s"!', e)
        super(elevator, self).cpacsExport(CPACSObj)
import aerotess.corrected._software as _software
