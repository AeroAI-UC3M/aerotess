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
from ..Atmosphere.atmosphere import atmosphere
from ..Engine.engine import engine
from ..Fuel.fuel import fuel
from ..Payload.payload import payload
from ..Pylon.pylon import pylon
from ..Strut.strut import strut
from ..Systems.systems import systems
from ..Fuselage.fuselage import fuselage
from ..Htp.htp import htp
from ..Vtp.vtp import vtp
from ..Wing.wing import wing
from ..LandingGear.landingGear import landingGear
from ..Tool.tool import tool
from .Aerodynamic.cD0 import cD0
from .Aerodynamic.cDCR import cDCR
from .Aerodynamic.cLCR import cLCR
from .Aerodynamic.cLL import cLL
from .Aerodynamic.cDL import cDL
from .Aerodynamic.cLMAX import cLMAX
from .Aerodynamic.cLTO import cLTO
from .Aerodynamic.cDTO import cDTO
from .Aerodynamic.loDCLIMB import loDCLIMB
from .Aerodynamic.loDCR import loDCR
from .Aerodynamic.loDLOI import loDLOI
from .Aerodynamic.loDTO import loDTO
from .Aerodynamic.oswald import oswald
from .Aerodynamic.cLROLL import cLROLL
from .CoG.posCoG import posCoG
from .CoG.posNP import posNP
from .CoG.posCoGOEM import posCoGOEM
from .CoG.posCoGMIN import posCoGMIN
from .CoG.posCoGMAX import posCoGMAX
from .CoG.static_margin import static_margin
from .Crew.nCabinCrew import nCabinCrew
from .Crew.nPilot import nPilot
from .DOC.COC import COC
from .DOC.COO import COO
from .DOC.C1 import C1
from .DOC.C2 import C2
from .DOC.DOC import DOC
from .DOC.USDexchangeEURO import USDexchangeEURO
from .DOC.aFactor import aFactor
from .DOC.costCap import costCap
from .DOC.costCrew import costCrew
from .DOC.costDepreciation import costDepreciation
from .DOC.costFuel import costFuel
from .DOC.costGround import costGround
from .DOC.costInsurance import costInsurance
from .DOC.costInterest import costInterest
from .DOC.costLanding import costLanding
from .DOC.costMaintenance import costMaintenance
from .DOC.costNavigation import costNavigation
from .DOC.flightCycles import flightCycles
from .DOC.inflation import inflation
from .DOC.priceAircraft import priceAircraft
from .DOC.priceFuel import priceFuel
from .DOC.tBlock import tBlock
from .DOC.utilization import utilization
from .Inertia.massIXmTOM import massIXmTOM
from .Inertia.massIXmZFW import massIXmZFW
from .Inertia.massIXoEM import massIXoEM
from .Inertia.massIYmTOM import massIYmTOM
from .Inertia.massIYmZFW import massIYmZFW
from .Inertia.massIYoEM import massIYoEM
from .Inertia.massIZmTOM import massIZmTOM
from .Inertia.massIZmZFW import massIZmZFW
from .Inertia.massIZoEM import massIZoEM
from .Mass.mLM import mLM
from .Mass.mTOM import mTOM
from .Mass.mZFW import mZFW
from .Mass.oEM import oEM
from .Mass.oIM import oIM
from .Parameter.uID import uID
from .Performance.IASCLIMB import IASCLIMB
from .Performance.IASDESCENT import IASDESCENT
from .Performance.altCR import altCR
from .Performance.desRange import desRange
from .Performance.distCLIMB import distCLIMB
from .Performance.distCR import distCR
from .Performance.distDESCENT import distDESCENT
from .Performance.distRES import distRES
from .Performance.gammaCLIMB import gammaCLIMB
from .Performance.gammaDESCENT import gammaDESCENT
from .Performance.machCR import machCR
from .Performance.machALT import machALT
from .Performance.rangeType import rangeType
from .Performance.sLFL import sLFL
from .Performance.sTOFL import sTOFL
from .Performance.timeCLIMB import timeCLIMB
from .Performance.timeCLIMBAlternate import timeCLIMBAlternate
from .Performance.timeCR import timeCR
from .Performance.timeDESCENT import timeDESCENT
from .Performance.timeRES import timeRES
from .Sizing.twTO import twTO
from .Sizing.wsL import wsL
from .Sizing.wsMAX import wsMAX
from .Sizing.wsTO import wsTO
from .DOC.costEmissionTrade import costEmissionTrade
from .DOC.tFlight import tFlight
from .DOC.costEngineMaintenance import costEngineMaintenance
from .DOC.costAircraftMaintenance import costAircraftMaintenance
from .Sizing.twFAR25121a import twFAR25121a
from .Sizing.twFAR25121b import twFAR25121b
from .Sizing.twTOP25 import twTOP25
from .Performance.sTOFLISA import sTOFLISA
from aerotess.corrected.Handler.Aircraft import aircraft
from aerotess.corrected.Handler.Parameter import parameter

class Aircraft(aircraft):
    """
    The global aircraft class holds parameters and components adjacent to the aircraft.
    It inherits the component class to access exceptions and stuff.
    """

    def __init__(self, parent=None):
        """
        will initialize all values upon creation of the instance. Mainly used for documentation
        """
        aircraft.__init__(self, parent)
        self.id = 'aircraft'
        self.level = 1
        self.modelUID = uID(cpacsPath='/cpacs/toolspecific/aerotess/aircraftModelUID', parent=self)
        self.version = parameter(value=0.1, cpacsPath='/cpacs/header/version', parent=self)
        self.mLM = mLM(value=15.0, cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/designMasses/mMLM/mass', parent=self)
        self.mTOM = mTOM(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/designMasses/mTOM/mass', parent=self)
        self.mZFW = mZFW(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/designMasses/mZFM/mass', parent=self)
        self.oEM = oEM(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/massDescription/mass', parent=self)
        self.oIM = oIM(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/mOperatorItems/massDescription/mass', parent=self)
        self.posCoG = posCoG(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/designMasses/mTOM/location/x', parent=self)
        self.posNP = posNP(parent=self)
        self.posCoGOEM = posCoGOEM(parent=self)
        self.posCoGMIN = posCoGMIN(parent=self)
        self.posCoGMAX = posCoGMAX(parent=self)
        self.static_margin = static_margin(parent=self)
        self.massIXmTOM = massIXmTOM(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/designMasses/mTOM/massInertia/Jxx', parent=self)
        self.massIYmTOM = massIYmTOM(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/designMasses/mTOM/massInertia/Jyy', parent=self)
        self.massIZmTOM = massIZmTOM(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/designMasses/mTOM/massInertia/Jzz', parent=self)
        self.massIXmZFW = massIXmZFW(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/designMasses/mZFM/massInertia/Jxx', parent=self)
        self.massIYmZFW = massIYmZFW(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/designMasses/mZFM/massInertia/Jyy', parent=self)
        self.massIZmZFW = massIZmZFW(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/designMasses/mZFM/massInertia/Jzz', parent=self)
        self.massIXoEM = massIXoEM(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/massDescription/massInertia/Jxx', parent=self)
        self.massIYoEM = massIYoEM(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/massDescription/massInertia/Jyy', parent=self)
        self.massIZoEM = massIZoEM(cpacsPath='/cpacs/vehicles/aircraft/model/analyses/massBreakdown/mOEM/massDescription/massInertia/Jzz', parent=self)
        self.desRange = desRange(parent=self)
        self.machCR = machCR(cpacsPath='/cpacs/vehicles/aircraft/model/global/machCruise', parent=self)
        self.machALT = machALT(parent=self)
        self.altCR = altCR(parent=self)
        self.sTOFL = sTOFL(parent=self)
        self.sTOFLISA = sTOFLISA(parent=self)
        self.sLFL = sLFL(parent=self)
        self.rangeType = rangeType(parent=self)
        self.timeRES = timeRES(parent=self)
        self.timeDESCENT = timeDESCENT(parent=self)
        self.timeCLIMB = timeCLIMB(parent=self)
        self.timeCLIMBAlternate = timeCLIMBAlternate(parent=self)
        self.timeCR = timeCR(parent=self)
        self.distRES = distRES(parent=self)
        self.distDESCENT = distDESCENT(parent=self)
        self.distCLIMB = distCLIMB(parent=self)
        self.distCR = distCR(parent=self)
        self.gammaCLIMB = gammaCLIMB(parent=self)
        self.gammaDESCENT = gammaDESCENT(parent=self)
        self.IASCLIMB = IASCLIMB(parent=self)
        self.IASDESCENT = IASDESCENT(parent=self)
        self.nPilot = nPilot(parent=self)
        self.nCabinCrew = nCabinCrew(parent=self)
        self.wsTO = wsTO(parent=self)
        self.wsL = wsL(parent=self)
        self.wsMAX = wsMAX(parent=self)
        self.twTO = twTO(parent=self)
        self.twFAR20121a = twFAR25121a(parent=self)
        self.twFAR20121b = twFAR25121b(parent=self)
        self.twTOP25 = twTOP25(parent=self)
        self.cLCR = cLCR(parent=self)
        self.cLMAX = cLMAX(parent=self)
        self.cLTO = cLTO(parent=self)
        self.cLL = cLL(parent=self)
        self.cDCR = cDCR(parent=self)
        self.cDTO = cDTO(parent=self)
        self.cDL = cDL(parent=self)
        self.cD0 = cD0(parent=self)
        self.loDCR = loDCR(parent=self)
        self.loDTO = loDTO(parent=self)
        self.loDLOI = loDLOI(parent=self)
        self.loDCLIMB = loDCLIMB(parent=self)
        self.oswald = oswald(parent=self)
        self.cLROLL = cLROLL(parent=self)
        self.aFactor = aFactor(parent=self)
        self.inflation = inflation(parent=self)
        self.USDexchangeEURO = USDexchangeEURO(parent=self)
        self.tBlock = tBlock(parent=self)
        self.tFlight = tFlight(parent=self)
        self.utilization = utilization(parent=self)
        self.costDepreciation = costDepreciation(parent=self)
        self.costFuel = costFuel(parent=self)
        self.costMaintenance = costMaintenance(parent=self)
        self.costAircraftMaintenance = costAircraftMaintenance(parent=self)
        self.costEngineMaintenance = costEngineMaintenance(parent=self)
        self.costCrew = costCrew(parent=self)
        self.costCap = costCap(parent=self)
        self.costGround = costGround(parent=self)
        self.costNavigation = costNavigation(parent=self)
        self.costLanding = costLanding(parent=self)
        self.costInterest = costInterest(parent=self)
        self.costInsurance = costInsurance(parent=self)
        self.costEmissionTrade = costEmissionTrade(parent=self)
        self.flightCycles = flightCycles(parent=self)
        self.priceFuel = priceFuel(parent=self)
        self.priceAircraft = priceAircraft(parent=self)
        self.DOC = DOC(parent=self)
        self.COC = COC(parent=self)
        self.COO = COO(parent=self)
        self.C1 = C1(parent=self)
        self.C2 = C2(parent=self)
        self.aFactor = aFactor(parent=self)
        self.costCap = costCap(parent=self)
        self.flightCycles = flightCycles(parent=self)
        self.wing = wing(self)
        self.strut = strut(self)
        self.fuselage = fuselage(self)
        self.vtp = vtp(self)
        self.htp = htp(self)
        self.engine = engine(self)
        self.landingGear = landingGear(self)
        self.systems = systems(self)
        self.payload = payload(self)
        self.pylon = pylon(self)
        self.fuel = fuel(self)
        self.atmosphere = atmosphere(self)
        self.tool = tool(self)

    def calcPayloadRange(self):
        """
        Is used to calculate a Paylaod Range Diagramm of the Aircraft configuration
        should not be triggered unless AeroTESS has already reached convergence
        """
        self.log.info('AeroTESS PLOT: Calculation PayloadRange Diagram')
        self.log.info('AeroTESS PLOT: .. this will trigger three calcAuto runs')
        self.freeze()
        self.desRange.setStatus('calc')
        self.distCR.setStatus('calc')
        self.distCLIMB.setStatus('calc')
        self.distDESCENT.setStatus('calc')
        self.distRES.setStatus('calc')
        self.timeCR.setStatus('calc')
        self.timeCLIMB.setStatus('calc')
        self.timeDESCENT.setStatus('calc')
        self.timeRES.setStatus('calc')
        self.fuel.mFuelCR.setStatus('calc')
        self.fuel.mFuelCLIMB.setStatus('calc')
        self.fuel.mFuelDESCENT.setStatus('calc')
        self.fuel.mFuelRES.setStatus('calc')
        maxPayload = self.payload.mPayload.getValue()
        maxZFW = self.mZFW.getValue()
        maxTOM = self.mTOM.getValue()
        oEM = self.oEM.getValue()
        maxLM = self.mLM.getValue()
        maxFuel = self.fuel.mFuelMAX.getValue()
        data = {'designRange': self.desRange.getValue(), 'maxTOM': maxTOM, 'maxZFW': maxZFW, 'maxPayload': maxPayload, 'maxLM': maxLM, 'maxFuel': maxFuel, 'maxRange': None, 'range': [], 'fuel': [], 'payload': [], 'takeoffMass': [], 'landingMass': []}
        data['range'].append(0.0)
        data['payload'].append(self.payload.mPayload.getValue())
        data['fuel'].append(0.0)
        data['takeoffMass'].append(self.payload.mPayload.getValue() + oEM)
        data['landingMass'].append(self.payload.mPayload.getValue() + oEM)
        if maxTOM - oEM - self.payload.mPayload.getValue() < self.fuel.mFuelMAX.getValue():
            self.fuel.mFM.setValueFix(maxTOM - oEM - self.payload.mPayload.getValue())
        else:
            self.log.debug('AeroTESS PLOT: Payload Failure Can not Reach maximum Fuel Mass')
            self.fuel.mFM.setValueFix(self.fuel.mFuelMAX.getValue())
        self.calcAuto()
        data['range'].append(py2_div(self.desRange.getValue(), 1000.0))
        data['payload'].append(self.payload.mPayload.getValue())
        data['fuel'].append(self.fuel.mFM.getValue())
        data['takeoffMass'].append(self.fuel.mFM.getValue() + self.payload.mPayload.getValue() + oEM)
        data['landingMass'].append(self.payload.mPayload.getValue() + oEM)
        addWeight = maxTOM - oEM
        maxFuel = self.fuel.mFuelMAX.getValue()
        if maxFuel >= addWeight:
            self.fuel.mFM.setValueFix(addWeight)
            self.payload.mPayload.setValueFix(0.0)
        else:
            self.fuel.mFM.setValueFix(maxFuel)
            self.payload.mPayload.setValueFix(addWeight - maxFuel)
        self.calcAuto()
        data['range'].append(py2_div(self.desRange.getValue(), 1000.0))
        data['payload'].append(self.payload.mPayload.getValue())
        data['fuel'].append(self.fuel.mFM.getValue())
        data['takeoffMass'].append(self.fuel.mFM.getValue() + self.payload.mPayload.getValue() + oEM)
        data['landingMass'].append(self.payload.mPayload.getValue() + oEM)
        self.payload.mPayload.setValueFix(0.0)
        self.calcAuto()
        data['maxRange'] = self.desRange.getValue()
        data['range'].append(py2_div(self.desRange.getValue(), 1000.0))
        data['payload'].append(self.payload.mPayload.getValue())
        data['fuel'].append(self.fuel.mFM.getValue())
        data['takeoffMass'].append(self.fuel.mFM.getValue() + self.payload.mPayload.getValue() + oEM)
        data['landingMass'].append(self.payload.mPayload.getValue() + oEM)
        return data

    def getMTOMBreakdownData(self):
        """
        Needs to be called before the payload range calculation.
        Otherwise the aircraft data will have changed to data at ferry range.
        :return:
        """
        data = {'wing': self.wing.mWing.getValue(), 'htp': self.htp.mHtp.getValue(), 'vtp': self.vtp.mVtp.getValue(), 'fuselage': self.fuselage.mFuselage.getValue(), 'engine': self.engine.mEngine.getValue(), 'pylon': self.pylon.mPylon.getValue(), 'systems': self.systems.mSystems.getValue(), 'landingGear': self.landingGear.mLandingGear.getValue(), 'payload': self.payload.mPayload.getValue(), 'oIM': self.oIM.getValue(), 'fuel': self.fuel.mFM.getValue()}
        return data

    def getMFuelBreakdownData(self):
        """
        Needs to be called before the payload range calculation.
        Otherwise the aircraft data will have changed to data at ferry range.
        :return:
        """
        data = {'mFuelCR': self.fuel.mFuelCR.getValue(), 'mFuelCLIMB': self.fuel.mFuelCLIMB.getValue(), 'mFuelDESCENT': self.fuel.mFuelDESCENT.getValue(), 'mFuelTO': self.fuel.mFuelTO.getValue(), 'mFuelRES': self.fuel.mFuelRES.getValue()}
        return data

    def getOEMBreakdownData(self):
        """
        Needs to be called before the payload range calculation.
        Otherwise the aircraft data will have changed to data at ferry range.
        :return:
        """
        data = {'wing': self.wing.mWing.getValue(), 'htp': self.htp.mHtp.getValue(), 'vtp': self.vtp.mVtp.getValue(), 'fuselage': self.fuselage.mFuselage.getValue(), 'engine': self.engine.mEngine.getValue(), 'pylon': self.pylon.mPylon.getValue(), 'systems': self.systems.mSystems.getValue(), 'landingGear': self.landingGear.mLandingGear.getValue(), 'oIM': self.oIM.getValue()}
        return data

    def getDragBreakdownData(self):
        """
        Needs to be called before the payload range calculation.
        Otherwise the aircraft data will have changed to data at ferry range.
        :return:
        """
        data = {'wing': self.wing.cD0c.getValue(), 'htp': self.htp.cD0c.getValue(), 'vtp': self.vtp.cD0c.getValue(), 'fuselage': self.fuselage.cD0c.getValue(), 'engine': self.engine.cD0c.getValue()}
        return data

    def getDOCBreakdownData(self):
        """
        Needs to be called before the payload range calculation.
        Otherwise the aircraft data will have changed to data at ferry range.
        :return:
        """
        data = {'costCrew': self.costCrew.getValue(), 'costCap': self.costCap.getValue(), 'costFuel': self.costFuel.getValue(), 'costLanding': self.costLanding.getValue(), 'costGround': self.costGround.getValue(), 'costNavigation': self.costNavigation.getValue(), 'costMaintenance': self.costMaintenance.getValue()}
        return data

    def getCOCBreakdownData(self):
        """
        Needs to be called before the payload range calculation.
        Otherwise the aircraft data will have changed to data at ferry range.
        :return:
        """
        data = {'costCrew': self.costCrew.getValue(), 'costFuel': self.costFuel.getValue(), 'costMaintenance': self.costMaintenance.getValue(), 'costNavigation': self.costNavigation.getValue(), 'costLanding': self.costLanding.getValue(), 'costGround': self.costGround.getValue()}
        return data

    def getFullData(self):
        """
        Returns a dictionary with the values of all parameters.
        :return:
        """
        pass

    def createPlots(self, plotsDir):
        """
        Calls the plotAircraft function from lib.matplotlib
        """
        import aerotess.corrected.Lib.Matplotlib.plotAircraft as plotAircraftLib
        mTOMData = self.getMTOMBreakdownData()
        mFuelData = self.getMFuelBreakdownData()
        oEMData = self.getOEMBreakdownData()
        dragData = self.getDragBreakdownData()
        docData = self.getDOCBreakdownData()
        cocData = self.getCOCBreakdownData()
        payloadRangeData = self.calcPayloadRange()
        plotAircraftLib.plotAircraft(plotsDir, self, mTOMData, mFuelData, oEMData, dragData, docData, cocData, payloadRangeData)

    def deactivateStrut(self):
        for para in sorted(self.strut.__dict__, key=str.lower):
            para = getattr(self.strut, para)
            if issubclass(para.__class__, parameter):
                para.setValueFix(0.0)

    def setFixed(self, config):
        """
        Sets additionally fixed values for the configuration.

        :return:
        """
        if not config['includeStrut']:
            self.deactivateStrut()
        else:
            self.strut.active.setValueFix(1.0)
        self.htp.airfoilr.tc.setValueFix(0.1)
        self.htp.airfoilt.tc.setValueFix(0.1)
        self.vtp.airfoilr.tc.setValueFix(0.1)
        self.vtp.airfoilt.tc.setValueFix(0.1)

    def postImportInit(self, cpacsIn):
        """
        Initializes additional parameters after the import of the input file.
        :return:
        """
        self.atmosphere.hCR.setValueFix(self.altCR.getValue())
        self.atmosphere.MaCR.setValueFix(self.machCR.getValue())
        self.atmosphere.MaFL160.setValueFix(self.machALT.getValue())
