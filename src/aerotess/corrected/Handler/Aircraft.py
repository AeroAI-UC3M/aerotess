# Modified by the AeroTESS project (UC3M): Python 3 and corrections, see src/aerotess/corrected/MODIFICATIONS.md
from .Component import component
from aerotess.corrected.Handler.Exceptions import NotConvergingError

class aircraft(component):
    """
    Base class for aircraft design knowledge bases.
    """

    def report(self):
        """
        Looking up init values for all Objects that are existent in the calculation modules
        If Parameter is a subclass of component inits will be called!
        """
        self.log.info('')
        self.log.info('##############################################################################')
        self.log.info('AeroTESS Report')
        self.log.info('displaying values of all parameters')
        self.log.info('##############################################################################')
        self.reporter()
        self.log.info('AeroTESS REPORT: done.')

    def createDoc(self):
        """
        will look up all adjacent cpacsPaths or checks if an own cpacsImport method was applied
        """
        self.log.info('')
        self.log.info('##############################################################################')
        self.log.info('AeroTESS DOCU')
        self.log.info('building an aircraft and start creating documentation files')
        self.log.info('##############################################################################')
        self.documenter(self, parentFolder='./aerotess/corrected/doc/Components/')
        self.log.info('AeroTESS DOCU: done.')

    def checkInits(self):
        self.inits()

    def check(self):
        """
        Looking up fixed values for all Objects that are existent in the calculation modules
        If a parameter is fixed and all callees as well throw a warning
        """
        self.log.info('')
        self.log.info('##############################################################################')
        self.log.info('AeroTESS Check')
        self.log.info('looking for inconsistencies in the calculation')
        self.log.info('##############################################################################')
        self.checker()
        self.log.info('AeroTESS CHECK: done.')

    def inputs(self):
        """
        Looking up fixed values for all Objects that are existent in the calculation modules
        If Parameter is a subclass of component inputs will be called!
        """
        self.log.info('')
        self.log.info('##############################################################################')
        self.log.info('AeroTESS Inputs')
        self.log.info('the following values are fixed and will not be altered!')
        self.log.info('##############################################################################')
        self.inputer()
        _physics.check_bypass_ratio(self)
        _physics.check_new_inputs(self)
        self.log.info('AeroTESS INPUTS: done.')

    def calcAuto(self, discipline=None, deviationAmplitude=0.0, debug=False, maxIterations=2000, update=False):
        """
        Call Calc for self
        Validate Self
        if validation gives back an error than rerun
        Quit if Calc is called more than 2000 times

        ...todo :

           Capsle the initialising loops into a single routine
        """
        self.log.info('')
        self.log.info('##############################################################################')
        self.log.info('AeroTESS CALCAuto')
        self.log.info('calculation run will be repeated till converged')
        self.log.info('##############################################################################')
        count = 6
        for i in range(count):
            self.preCalc(debug, i, update=update)
        while not self.converge(True):
            self.log.info('AeroTESS CALC: Iteration %i', count)
            self.calc(discipline, deviationAmplitude, update=update)
            if not update:
                self.update(discipline)
            if debug:
                self.report()
                raw_input('Press Enter to continue')
            count += 1
            if count > maxIterations:
                self.log.info('##############################################################################')
                self.log.info('##############################################################################')
                self.log.error('AeroTESS CALC: more than ' + str(maxIterations) + ' Iterations in calcAuto, hence quitting')
                raise NotConvergingError(*_physics.quit_args(self))
        _physics.check_end(self)
        self.log.info('AeroTESS CALCAuto: done.')

    def sensitivity(self, barPlotsDir, csvFile):
        """
        Creates a Sensitivity representation
        """
        self.log.info('')
        self.log.info('##############################################################################')
        self.log.info('AeroTESS Sensitivity')
        self.log.info('sensitivity for all parameters will be calculated')
        self.log.info('##############################################################################')
        with open(csvFile, 'w') as senseFile:
            self.sense(self, barPlotsDir, senseFile)
        self.log.info('AeroTESS SENSE: done.')

    def logState(self):
        self.log.debug('AIRCRAFT MASSES:')
        self.log.debug('\t %s' % self.mLM.getStringRepresentation())
        self.log.debug('\t %s' % self.mTOM.getStringRepresentation())
        self.log.debug('\t %s' % self.mZFW.getStringRepresentation())
        self.log.debug('\t %s' % self.oEM.getStringRepresentation())
        self.log.debug('\t %s' % self.oIM.getStringRepresentation())
        self.log.debug('\t %s' % self.fuel.mFM.getStringRepresentation())
        self.log.debug('FUEL MASSES:')
        self.log.debug('\t %s' % self.fuel.mFuelTO.getStringRepresentation())
        self.log.debug('\t %s' % self.fuel.mFuelCLIMB.getStringRepresentation())
        self.log.debug('\t %s' % self.fuel.mFuelCR.getStringRepresentation())
        self.log.debug('\t %s' % self.fuel.mFuelDESCENT.getStringRepresentation())
        self.log.debug('\t %s' % self.fuel.mFuelCLIMBAlternate.getStringRepresentation())
        self.log.debug('\t %s' % self.fuel.mFuelRES.getStringRepresentation())
        self.log.debug('WING GEOMETRY:')
        self.log.debug('\t %s' % self.wing.refArea.getStringRepresentation())
        self.log.debug('\t %s' % self.wing.span.getStringRepresentation())
        self.log.debug('\t %s' % self.wing.taperRatio.getStringRepresentation())
        self.log.debug('\t %s' % self.wing.aspectRatio.getStringRepresentation())
        self.log.debug('\t %s' % self.wing.cMAC.getStringRepresentation())
        self.log.debug('ENGINE PARAMETERS:')
        self.log.debug('\t %s' % self.engine.sfcCR.getStringRepresentation())
        self.log.debug('\t %s' % self.engine.dEngine.getStringRepresentation())
        self.log.debug('\t %s' % self.engine.mDotEngine.getStringRepresentation())
        self.log.debug('\t %s' % self.engine.thrustTO.getStringRepresentation())
        self.log.debug('\t %s' % self.engine.thrustCR.getStringRepresentation())
        self.log.debug('\t %s' % self.engine.OPR.getStringRepresentation())
        self.log.debug('\t %s' % self.engine.bypassRatio.getStringRepresentation())
        self.log.debug('\t %s' % self.engine.etaProp.getStringRepresentation())
        self.log.debug('AIRCRAFT AERODYNAMIC PARAMETERS:')
        self.log.debug('\t %s' % self.cD0.getStringRepresentation())
        self.log.debug('\t %s' % self.cDCR.getStringRepresentation())
        self.log.debug('\t %s' % self.cLCR.getStringRepresentation())
        self.log.debug('\t %s' % self.cLTO.getStringRepresentation())
        self.log.debug('\t %s' % self.oswald.getStringRepresentation())
        self.log.debug('\t %s' % self.loDTO.getStringRepresentation())
        self.log.debug('\t %s' % self.loDCR.getStringRepresentation())
        self.log.debug('\t %s' % self.loDLOI.getStringRepresentation())

    def importCPACS(self, path='.\\cpacs.xml'):
        """
        Looks for parameter.CPACSPath in CPACSFilse defined by Path
        Transfers Value is possible
        Input Values will be set to 'fix'
        """
        from aerotess.corrected.Lib.TIGL.tigl import openTIGL
        from aerotess.corrected.Lib.TIXI.tixi import openTIXI, closeXML, getText
        self.log.info('')
        self.log.info('##############################################################################')
        self.log.info('AeroTESS CPACS Import from %s' % path)
        self.log.info('trying to import and fix parameters')
        self.log.info('##############################################################################')
        TIXIHandle = openTIXI(path)
        modelUID = getText(TIXIHandle, '/cpacs/toolspecific/aerotess/aircraftModelUID')
        if modelUID is None:
            self.log.info('AeroTESS IMPORT: No modelUID specified in the toolspecific Block')
            try:
                modelUID = self.modelUID.getValue()
                self.log.info('AeroTESS IMPORT: loaded modelUID from AeroTESS')
            except AttributeError:
                modelUID = None
                self.log.info('AeroTESS IMPORT: could not load modelUID from AeroTESS')
        if modelUID is not None:
            TIGLHandle = openTIGL(TIXIHandle, modelUID)
            if TIGLHandle is not None:
                self.log.debug('AeroTESS IMPORT: Opened TIXI and TIGL in Component')
        else:
            TIGLHandle = None
            self.log.debug('AeroTESS IMPORT: Opened only TIXI in Component as no modelUID was specified')
        self.importer(path, TIXIHandle, TIGLHandle)
        self.log.info('AeroTESS IMPORT: done.')
        closeXML(TIXIHandle)

    def exportCPACS(self, CPACSObj):
        """
        This methods exports all parameters nested in the component.
        Nested Components will be called as well.
        cpacsExport takes a CPACSObj that is an object from the CPACS class
        derived from the XML Schema Definition of CPACS
        """
        self.cpacsExport(CPACSObj)

    def createPlots(self, plotsDir):
        """
        Creating plots for result analysis.
        """
        pass

    def freemindExport(self, folder, withValues=True):
        """
        This methods exports all parameters nested in the component.
        Nested Components will be called as well.
        Folder is an optional argument that specifies the output location of the mindMaps
        withValues specifies whether the values are included in the output or not.
        """
        self.log.info('')
        self.log.info('##############################################################################')
        self.log.info('AeroTESS Freemind Export to %s' % folder)
        self.log.info('creating Mindmaps for all parameters')
        self.log.info('##############################################################################')
        self.freemind(folder, withValues=withValues)
        self.log.info('AeroTESS MIND: done.')

    def setFixed(self, config):
        """
        Sets additionally fixed values for the configuration.
        This method can be reimplemented for each aircraft type.
        :return:
        """
        pass

    def postImportInit(self, cpacsIn):
        """
        Initializes additional parameters after the import of the input file.
        This method can be reimplemented for each aircraft type.
        :return:
        """
        pass
import aerotess.corrected._physics as _physics
