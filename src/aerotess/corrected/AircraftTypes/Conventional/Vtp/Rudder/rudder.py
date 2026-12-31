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
from .Geometry.span import span
from .Geometry.cRoot import cRoot
from .Geometry.cTip import cTip

class rudder(component):
    """
    Calculates the area, root chord and tip chord of the rudder.
    Assumes that the span of the rudder is equal to the span of the vtp.
    This assumption constrains the location of the rudder. 
                  
    :Author: Lisanne van Veen
    """

    def __init__(self, vtp, parent=None):
        if parent is None:
            parent = vtp
        component.__init__(self, parent)
        self.vtp = vtp
        self.id = 'rudder'
        self.level = 3
        self.refArea = refArea(parent=self)
        self.span = span(parent=self)
        self.cRoot = cRoot(parent=self)
        self.cTip = cTip(parent=self)

    def cpacsExport(self, CPACSObj):
        """
        this methods exports all parameters nested in the component. Nested Components will be called as well. 
        @param CPACSObj: the CPACS object holding the data for export
        """
        from aerotess.corrected.Lib.CPACS.Export.VTP.ControlSurface.Rudder.rudder import createRudder
        try:
            _software.require('D30', _software.tail_exported(self.vtp), py2_mod('the VTP %s has no exported geometry (level of detail other than 1)', self.vtp.id), element=py2_mod('rudder of %s', self.vtp.id))
            createRudder(CPACSObj, self.vtp, self)
        except (ZeroDivisionError, _software.ExportSkip) as e:
            self.log.warning('AeroTESS EXPORT: Rudder for VTP could not be created due to "%s"!', e)
        super(rudder, self).cpacsExport(CPACSObj)
import aerotess.corrected._software as _software
