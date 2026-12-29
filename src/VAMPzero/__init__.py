# Modified by the AeroTess project (UC3M) for Python 3: see src/VAMPzero/MODIFICATIONS.md
version = '0.8.1b'
import sys
import os
import shutil
import json
import importlib
import VAMPzero.Lib.CPACS.general as generalLib
from VAMPzero.Handler.Exceptions import NotConvergingError
from VAMPzero.Handler.Parameter import parameter

class Vampzero(object):
    """
    This class implements a convenience interface to setup a VAMPzero run.
    """

    def __init__(self, workingDir=None, deviationAmplitude=None, useMatlabInput=None):
        """
        Initialize VAMPzero with standard properties.
        """
        if workingDir is None:
            workingDir = os.path.abspath('.')
        self.workingDir = workingDir
        self.config = {}
        configFilePath = os.path.join(self.workingDir, 'configuration.json')
        if os.path.exists(configFilePath):
            with open(configFilePath, 'r') as jsonConfigFile:
                self.config = json.load(jsonConfigFile)
        if deviationAmplitude is not None:
            self.config['deviationAmplitude'] = deviationAmplitude
        if useMatlabInput is not None:
            self.config['useMatlabInput'] = useMatlabInput
        self.fillDefaultConfig()
        self.cpacsIn = os.path.join(self.workingDir, self.config['inputDir'], self.config['cpacsInput'])
        self.cpacsOut = os.path.join(self.workingDir, self.config['outputDir'], self.config['cpacsOutput'])
        self.matlabIn = os.path.join(self.workingDir, self.config['inputDir'], self.config['matlabInput'])
        self.resultFile = os.path.join(self.workingDir, self.config['returnDir'], self.config['resultFile'])
        self.resultOnErrorFile = os.path.join(self.workingDir, self.config['returnDir'], self.config['resultOnErrorFile'])
        self.mindMapsDir = os.path.join(self.workingDir, self.config['returnDir'], self.config['mindMapsDir'])
        self.plotsDir = os.path.join(self.workingDir, self.config['returnDir'], self.config['plotsDir'])
        self.barPlotsDir = os.path.join(self.workingDir, self.config['returnDir'], self.config['barPlotsDir'])
        self.sensitivitiesCsvFile = os.path.join(self.workingDir, self.config['returnDir'], self.config['sensitivitiesCsvFile'])
        self.loadExternalLibPaths()
        self.toolSettings = {}
        if not self.config['useMatlabInput']:
            self.readCpacsConfig()
        self.aircraft = None

    def createAircraft(self, aircraft_type):
        """
        Creates the top level aircraft model depending on the selected knowledge base for the design.

        :return:
        """
        aircraftLib = importlib.import_module('VAMPzero.AircraftTypes.%s.Aircraft.aircraft' % aircraft_type)
        self.aircraft = aircraftLib.Aircraft()

    def loadExternalLibPaths(self):
        import VAMPzero.Lib.TIXI.tixi as tixiLib
        import VAMPzero.Lib.TIGL.tigl as tiglLib
        if self.config['pathToTigl'] is not None:
            os.environ['PATH'] = os.pathsep.join([self.config['pathToTigl'], os.environ['PATH']])
        if self.config['pathToTixi'] is not None:
            os.environ['PATH'] = os.pathsep.join([self.config['pathToTixi'], os.environ['PATH']])
        tixiLib.loadTIXI(self.config['pathToTixi'])
        tiglLib.loadTIGL(self.config['pathToTigl'])

    def fillDefaultConfig(self):
        defaultConfig = {'inputDir': 'ToolInput', 'outputDir': 'ToolOutput', 'cpacsInput': 'toolInput.xml', 'matlabInput': 'toolInput.m', 'cpacsOutput': 'toolOutput.xml', 'returnDir': 'ReturnDirectory', 'useMatlabInput': False, 'calcSensitivities': False, 'deviationAmplitude': 0.0, 'resultFile': 'VAMPzero.m', 'resultOnErrorFile': 'ResultOnError.m', 'extendedOutput': False, 'createPlots': True, 'createMindMaps': True, 'notConvergingAction': 'exit', 'sensitivitiesCsvFile': 'sensitivities.csv', 'mindMapsDir': 'mindMaps', 'plotsDir': '.', 'barPlotsDir': 'barPlots', 'pathToTixi': None, 'pathToTigl': None, 'maxIterations': 1000, 'updateOnTheFly': True, 'debug': False, 'includeStrut': False, 'aircraftType': 'Conventional'}
        for key, value in defaultConfig.iteritems():
            if key not in self.config.keys():
                self.config[key] = value

    def readCpacsConfig(self):
        """
        Reads the tool settings from the cpacs input file
        and overwrites the previously set configuration values for all found settings.
        """
        import VAMPzero.Lib.TIXI.tixi as tixiLib
        TIXIHandle = tixiLib.openTIXI(self.cpacsIn)
        devFactorStr = tixiLib.getText(TIXIHandle, '/cpacs/toolspecific/vampZero/toolSettings/deviationAmplitude')
        if devFactorStr != None:
            devFactor = float(devFactorStr)
            self.config['deviationAmplitude'] = devFactor
        extendedOutput = tixiLib.getText(TIXIHandle, '/cpacs/toolspecific/vampZero/toolSettings/extendedOutput')
        if extendedOutput in ('False', 'false', '0.0', '0.', '0'):
            self.config['extendedOutput'] = False
        elif extendedOutput in ('True', 'true', '1.0', '1.', '1'):
            self.config['extendedOutput'] = True
        calcSensitivities = tixiLib.getText(TIXIHandle, '/cpacs/toolspecific/vampZero/toolSettings/calcSensitivities')
        if calcSensitivities in ('True', 'true', '1.0', '1.', '1'):
            self.config['calcSensitivities'] = True
        elif calcSensitivities in ('False', 'false', '0.0', '0.', '0'):
            self.config['calcSensitivities'] = False
        not_converging_action = tixiLib.getText(TIXIHandle, '/cpacs/toolspecific/vampZero/toolSettings/notConvergingAction')
        if not_converging_action in ('exit', 'copyInput', 'errorXML'):
            self.config['notConvergingAction'] = not_converging_action
        includeStrut = tixiLib.getText(TIXIHandle, '/cpacs/toolspecific/vampZero/toolSettings/includeStrut')
        if includeStrut in ('True', 'true', '1.0', '1.', '1'):
            self.config['includeStrut'] = True
        elif includeStrut in ('False', 'false', '0.0', '0.', '0'):
            self.config['includeStrut'] = False
        tixiLib.closeXML(TIXIHandle)

    def run(self):
        """
        Runs VAMPzero.
        """
        import VAMPzero.Lib.Matlab.importMatlab as importMatlabLib
        import VAMPzero.Lib.GUI.gui as guiLib
        import VAMPzero.Lib.TIXI.tixi as tixiLib
        import VAMPzero.Lib.CPACS.Export.export as exportLib
        try:
            self.createAircraft(self.config['aircraftType'])
            generalLib.printHeader()
            self.aircraft.setFixed(self.config)
            if self.config['useMatlabInput']:
                importMatlabLib.importMatlab(self.aircraft, self.matlabIn)
            else:
                guiLib.importGUI(self.aircraft, self.cpacsIn)
                tixiHandle = tixiLib.openTIXI(self.cpacsIn)
                hasModel = tixiLib.checkElement(tixiHandle, '/cpacs/vehicles/aircraft/model')
                if hasModel:
                    self.aircraft.importCPACS(self.cpacsIn)
                hasEngine = tixiLib.checkElement(tixiHandle, '/cpacs/vehicles/engines/engine')
                if hasEngine:
                    self.aircraft.engine.cpacsImport(self.cpacsIn)
            self.aircraft.postImportInit(self.cpacsIn)
            try:
                self.calc()
            except OverflowError:
                self.aircraft.log.info('##############################################################################')
                self.aircraft.log.info('##############################################################################')
                self.aircraft.log.error('VAMPzero CALC: An Overflow Error in Python occurred.')
                self.aircraft.log.error('VAMPzero CALC: Probably Your Calculation is not Converging')
                self.aircraft.log.error('VAMPzero CALC: Closing without success')
                generalLib.printFooter()
                exit()
            self.finish()
            self.setUIDs()
            self.exportToolspecific()
            generalLib.printFooter()
            return 0
        except NotConvergingError as err:
            generalLib.printFooter()
            exportLib.resultExport(self.aircraft, self.resultOnErrorFile, componentWise=True)
            if self.config['notConvergingAction'] in 'copyInput':
                shutil.copyfile(self.cpacsIn, self.cpacsOut)
                TIXIHandle = tixiLib.openTIXI(self.cpacsOut)
                tixiLib.addText(TIXIHandle, '/cpacs/toolspecific/vampZero/toolSettings/exitCondition', 'NOT CONVERGED')
                tixiLib.saveXML(self.cpacsOut, TIXIHandle)
                tixiLib.closeXML(TIXIHandle)
            elif self.config['notConvergingAction'] in 'errorXML':
                with open(self.cpacsOut, 'w') as outfile:
                    outfile.write('<cpacs><exitCondition>NOT CONVERGING</exitCondition></cpacs>')
            elif self.config['notConvergingAction'] in 'tryExportLastState':
                self.finish()
                self.setUIDs()
                self.exportToolspecific()
            sys.exit()

    def calc(self):
        self.aircraft.inputs()
        self.aircraft.calcAuto(deviationAmplitude=self.config['deviationAmplitude'], debug=self.config['debug'], maxIterations=self.config['maxIterations'], update=self.config['updateOnTheFly'])
        self.aircraft.inits()

    def finish(self):
        import VAMPzero.Lib.CPACS.Export.export as exportLib
        self.aircraft.realify()
        exportLib.cpacsExport(self.aircraft, self.cpacsOut)
        exportLib.resultExport(self.aircraft, self.resultFile, componentWise=True)
        self.aircraft.check()
        self.aircraft.report()
        if self.config['extendedOutput'] or self.config['createMindMaps']:
            self.aircraft.freemindExport(self.mindMapsDir, withValues=True)
        if self.config['extendedOutput'] or self.config['createPlots']:
            self.aircraft.createPlots(self.plotsDir)
        if self.config['calcSensitivities']:
            self.aircraft.sensitivity(self.barPlotsDir, self.sensitivitiesCsvFile)

    def setUIDs(self):
        import VAMPzero.Lib.CPACS.Export.export as exportLib
        import VAMPzero.Lib.CPACS.cpacs as cpacsLib
        CPACSObj = cpacsLib.parse(self.cpacsOut)
        cpacsPath = '/cpacs/vehicles/aircraft/model'
        myCPACSAircraft = exportLib.getObjfromXpath(CPACSObj, cpacsPath)
        myCPACSAircraft.set_uID(self.aircraft.modelUID.getValue())
        cpacsPath = '/cpacs/vehicles/aircraft/model/engines/engine'
        myCPACSEngine = exportLib.getObjfromXpath(CPACSObj, cpacsPath)
        myCPACSEngine.set_uID('model_engine')
        myCPACSEngine.set_engineUID(cpacsLib.stringUIDBaseType(valueOf_='engine'))
        myCPACSEngine.set_symmetry('x-z-plane')
        outfile = open(self.cpacsOut, 'w')
        CPACSObj.export(outfile, 0)
        outfile.close()

    def exportToolspecific(self):
        """
        Exports VAMPzeros own toolspecific part.
        This includes results for parameters which where marked for toolspecific export.
        """
        import VAMPzero.Lib.CPACS.Export.export as exportLib
        return exportLib.resultToolspecExport(self.aircraft, self.cpacsOut)
