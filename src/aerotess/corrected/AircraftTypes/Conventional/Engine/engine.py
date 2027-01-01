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
from aerotess.corrected._py3exp_compat import py2_str
from .Aerodynamic.cD0c import cD0c
from .Aerodynamic.cfLAM import cfLAM
from .Aerodynamic.cfTURB import cfTURB
from .Aerodynamic.formFactor import formFactor
from .Aerodynamic.reynoldsNr import reynoldsNr
from .CoG.posCoG import posCoG
from .Geometry.dEngine import dEngine
from .Geometry.lEngine import lEngine
from .Geometry.location import location
from .Geometry.wetArea import wetArea
from .Geometry.xEngine import xEngine
from .Geometry.yEngine import yEngine
from .Geometry.zEngine import zEngine
from .Inertia.massIX import massIX
from .Inertia.massIY import massIY
from .Inertia.massIZ import massIZ
from .Mass.mEngine import mEngine
from .Propulsion.OPR import OPR
from .Propulsion.TET import TET
from .Propulsion.bypassRatio import bypassRatio
from .Propulsion.etaCompr import etaCompr
from .Propulsion.etaFan import etaFan
from .Propulsion.etaProp import etaProp
from .Propulsion.etaTherm import etaTherm
from .Propulsion.etaTransm import etaTransm
from .Propulsion.etaTurb import etaTurb
from .Propulsion.mDotEngine import mDotEngine
from .Propulsion.nEngine import nEngine
from .Propulsion.sfcCR import sfcCR
from .Propulsion.sfcCLIMB import sfcCLIMB
from .Propulsion.sfcLOI import sfcLOI
from .Propulsion.thrustCR import thrustCR
from .Propulsion.thrustTO import thrustTO
from .Propulsion.thrustTWDat import thrustTWDat
from ..Aircraft.Parameter.uID import uID
from aerotess.corrected.Handler.Component import component
from .Aerodynamic.nLam import nLam
from .Aerodynamic.dCDOEI import dCDOEI
from .Propulsion.thrustTOISA import thrustTOISA

class engine(component):
    """
    
    .. todo:: 
    
       component engine: think about implementing engines 
       as singulars and the allowing multiple objects within one aircraft
       
    .. todo:: 
    
       component engine: currently more a mix of nacelle and engine
        
    """

    def __init__(self, aircraft, parent=None):
        """
        @Method: Component Constructor
        """
        component.__init__(self, parent)
        self.id = 'engine'
        self.aircraft = aircraft
        self.level = 2
        self.UID = uID(parent=self, cpacsPath='/cpacs/toolspecific/aerotess/engineUID')
        self.mEngine = mEngine(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mPowerUnits/massDescription/mass')
        self.posCoG = posCoG(parent=self)
        self.massIX = massIX(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mPowerUnits/massDescription/massInertia/Jxx')
        self.massIY = massIY(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mPowerUnits/massDescription/massInertia/Jyy')
        self.massIZ = massIZ(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mPowerUnits/massDescription/massInertia/Jzz')
        self.lEngine = lEngine(parent=self, cpacsPath='/cpacs/vehicles/engines/engine/geometry/length')
        self.dEngine = dEngine(parent=self, cpacsPath='/cpacs/vehicles/engines/engine/geometry/diameter')
        self.yEngine = yEngine(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/engines/engine/transformation/translation/y')
        self.xEngine = xEngine(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/engines/engine/transformation/translation/x')
        self.zEngine = zEngine(parent=self, cpacsPath='/cpacs/vehicles/aircraft/model/engines/engine/transformation/translation/z')
        self.wetArea = wetArea(parent=self)
        self.location = location(parent=self)
        self.formFactor = formFactor(parent=self)
        self.reynoldsNr = reynoldsNr(parent=self)
        self.cfLAM = cfLAM(parent=self)
        self.cfTURB = cfTURB(parent=self)
        self.cD0c = cD0c(parent=self)
        self.dCDOEI = dCDOEI(parent=self)
        self.nLam = nLam(parent=self)
        self.mDotEngine = mDotEngine(parent=self)
        self.thrustTO = thrustTO(parent=self, cpacsPath='/cpacs/vehicles/engines/engine/analysis/thrust00')
        self.thrustTOISA = thrustTOISA(parent=self)
        self.thrustCR = thrustCR(parent=self)
        self.nEngine = nEngine(parent=self)
        self.sfcCR = sfcCR(parent=self)
        self.sfcCLIMB = sfcCLIMB(parent=self)
        self.sfcLOI = sfcLOI(parent=self)
        self.bypassRatio = bypassRatio(parent=self, cpacsPath='/cpacs/vehicles/engines/engine/analysis/bpr00')
        self.thrustTWDat = thrustTWDat(parent=self, cpacsPath='/cpacs/toolspecific/tWDat/thrust00Scaling')
        self.etaCompr = etaCompr(parent=self)
        self.etaFan = etaFan(parent=self)
        self.etaProp = etaProp(parent=self)
        self.etaTherm = etaTherm(parent=self)
        self.etaTransm = etaTransm(parent=self)
        self.etaTurb = etaTurb(parent=self)
        self.TET = TET(parent=self)
        self.OPR = OPR(parent=self)

    def cpacsExport(self, CPACSObj):
        """
        Export routine for the engine
        """
        from aerotess.corrected.Lib.CPACS.Export.export import getObjfromXpath
        from aerotess.corrected.Lib.CPACS.cpacs import doubleBaseType, genericMassType, stringUIDBaseType, massInertiaType, pointAbsRelType, transformationType
        cpacsPath = '/cpacs/vehicles/aircraft/model/engines/engine'
        myEngine = getObjfromXpath(CPACSObj, cpacsPath)
        myEngine.set_uID('engine')
        myEngine.set_symmetry('x-z-plane')
        myEngine.set_parentUID(stringUIDBaseType(valueOf_='enginePylon'))
        x = doubleBaseType(valueOf_=py2_str(self.xEngine.getValue()))
        y = doubleBaseType(valueOf_=py2_str(self.yEngine.getValue()))
        z = doubleBaseType(valueOf_=py2_str(self.zEngine.getValue()))
        myTranslation = pointAbsRelType(refType='absGlobal', x=x, y=y, z=z)
        myTransformation = transformationType(translation=myTranslation)
        myEngine.set_transformation(myTransformation)
        mass = doubleBaseType(valueOf_=py2_str(self.mEngine.getValue()))
        massIX = doubleBaseType(valueOf_=py2_str(self.massIX.getValue()))
        massIY = doubleBaseType(valueOf_=py2_str(self.massIY.getValue()))
        massIZ = doubleBaseType(valueOf_=py2_str(self.massIZ.getValue()))
        massInertia = massInertiaType(Jxx=massIX, Jyy=massIY, Jzz=massIZ)
        cpacsPath = '/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mEM/mPowerUnits'
        mEngines = getObjfromXpath(CPACSObj, cpacsPath)
        massDescription = genericMassType(uID='engine_mass', mass=mass, parentUID=stringUIDBaseType(valueOf_='engine'), massInertia=massInertia)
        mEngines.set_massDescription(massDescription)
        super(engine, self).cpacsExport(CPACSObj)
        from aerotess.corrected.Lib.CPACS.Export.Wing.place import shift
        myEngine.get_transformation().get_translation().set_x(doubleBaseType(valueOf_=py2_str(self.xEngine.getValue() + shift(self))))
