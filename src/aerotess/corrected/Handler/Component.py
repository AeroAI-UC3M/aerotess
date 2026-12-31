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
import os
import inspect
from aerotess.corrected.Handler.Parameter import parameter
from aerotess.corrected.Lib.Log.log import zeroLogger
from aerotess.corrected.Handler.Types import zeroComplex

class component(object):
    """
    **Superclass for all Components**
    
    The class component is inherited by all other components in AeroTESS. It defines the methods 
    that can be used throughout the code.
    
    Most calls in this class are recursive and reflexive as they go through all nested components 
    and parameters. For example the calc method will call all nested calc methods. 
    
    * If the member is a parameter, its calc is called
    
    * If the member is a component and the component is nested deeper in the call hierarchy its calc is called
    
    Additionally, an arbitrary number of disciplines can be defined to only call the respective calc methods.   
    
    .. note:: 
    
       disicplines are only known to the parameters in a component.
       
    Several other methods, for reporting, error handling and logging are located in component. See the respective methods documentation     
    """

    def __init__(self, parent):
        self.parent = parent
        self.log = zeroLogger('Component')

    def copy(self, parent):
        """
        Returns a copy of the component.
        """
        new_component = self.__class__(self)
        new_component.parent = parent
        for para_name in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para_name)
            if issubclass(para.__class__, parameter) or issubclass(para.__class__, component):
                setattr(new_component, para_name, para.copy(self))

    def getParameters(self, sorting=str.lower, componentWise=True):

        def getParametersOnly():
            params = []
            for para in sorted(self.__dict__, key=str.lower):
                para = getattr(self, para)
                if issubclass(para.__class__, parameter):
                    params.append(para)
            return params

        def getComponentsOnly():
            params = []
            for para in sorted(self.__dict__, key=str.lower):
                para = getattr(self, para)
                if issubclass(para.__class__, component) and para.level > self.level:
                    params.append(para)
            return params
        params = getParametersOnly()
        for comp in getComponentsOnly():
            params.extend(comp.getParameters(componentWise))
        if componentWise:
            return params
        return sorted(params, key=lambda para: para['name'].lower())

    def reporter(self):
        """
        recursive call for the report Method
        """
        self.log.info('')
        self.log.info('AeroTESS REPORT: for component: %s' % self.id)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter):
                para.realify()
                para.help()
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, component) and para.level > self.level:
                para.reporter()

    def createMapping(self, fileHandler):
        """
        @param fileHandler: to write mapping instructions
        """
        self.log.info('AeroTESS MAP: for component: %s' % self.id)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter) and para.getCpacsPath() != '':
                cpacsPath = para.getCpacsPath()
                fileHandler.write('    <map:mapping mode="delete" >\n')
                fileHandler.write('        <map:source>' + cpacsPath + '</map:source>\n')
                fileHandler.write('        <map:target>' + cpacsPath + '</map:target>\n')
                fileHandler.write('    </map:mapping>\n')
                self.log.debug('AeroTESS MAP: added item: %s to output mapping ' % cpacsPath)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, component) and para.level > self.level:
                para.createMapping(fileHandler)

    def documenter(self, myAircraft, parentFolder):
        """
        recursive call for the createDoc method
        """
        from aerotess.corrected.Lib.Sphinx.createDisciplineDoc import createDisciplineDoc
        from aerotess.corrected.Lib.Sphinx.createComponentDoc import createComponentDoc
        self.log.info('')
        self.log.info('AeroTESS DOCU: for component: %s' % self.id)
        parentFolder = parentFolder + self.id + '/'
        disciplines = {}
        components = []
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter) and para['name'].find('uID') == -1:
                para.createDoc(myAircraft, parentFolder)
                if not para['discipline'] in disciplines:
                    disciplines[para['discipline']] = []
                disciplines[para['discipline']].append(para['name'])
            if issubclass(para.__class__, component) and para.level > self.level:
                if not para in components:
                    components.append(para)
        createDisciplineDoc(disciplines, parentFolder)
        createComponentDoc(self, self.__doc__, components, disciplines, parentFolder)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, component) and para.level > self.level:
                para.documenter(myAircraft, parentFolder)

    def inits(self):
        """
        Looking up init values for all Objects that are existent in the calculation modules
        If Parameter is a subclass of component inits will be called! 
        """

        def checkStatus(para):
            """
            Checks whether the status of the parameter is init 
            """
            if para.getStatus() == 'init':
                self.log.debug('    - %-*s is only initialized! Value is: %s' % (15, para.getName(), str(para.getValue())))
        self.log.debug('')
        self.log.debug('AeroTESS INIT: for component: %s' % self.id)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter):
                checkStatus(para)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, component) and para.level > self.level:
                para.inits()

    def converge(self, converged):
        """
        Validation of all Classes that are existent in the calculation modules
        All Parameters of Type List are checked of the Calculation Switch in entry [2]
        All Parameter of Type Aircraft are ignored
        If Parameter is a subclass of component validate will be called! 
        """
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter):
                if type(para.getValue()) == float or type(para.getValue()) == zeroComplex:
                    parameterConverged = para.checkConvergence()
                    if not parameterConverged:
                        converged = False
        if converged:
            for para in py2_dict_keys(self.__dict__):
                para = getattr(self, para)
                if issubclass(para.__class__, component) and para.level > self.level:
                    componentConverged = para.converge(converged)
                    if not componentConverged:
                        converged = False
        if not converged:
            self.log.debug('AeroTESS CONV: At least one parameter/component in: %s did not converge' % self.id)
        elif converged:
            self.log.info('AeroTESS CONV: %-19s converged' % self.id)
        return converged

    def freeze(self):
        """
        Locking up fixed values for all Objects that are existent in the calculation modules
        If Parameter is a subclass of component freeze will be called!
        @todo: Enter possibility to lock only parameters of a certain discipline! 
        """
        self.log.debug('AeroTESS FREEZE: for component: %s' % self.id)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter):
                para.setStatus('fix')
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, component) and para.level > self.level:
                para.freeze()

    def realify(self):
        """
        This function goes thruogh all nested components and parameters and tries to complexify
        all parameters found to set them to type zeroComplex
        """
        self.log.debug('')
        self.log.debug('AeroTESS REAL: for component: %s' % self.id)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter):
                para.realify()
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, component) and para.level > self.level:
                para.realify()

    def complexify(self):
        """
        This function goes thruogh all nested components and parameters and tries to complexify
        all parameters found to set them to type zeroComplex
        """
        self.log.debug('')
        self.log.debug('AeroTESS COMPLEX: for component: %s' % self.id)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter):
                para.complexify()
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, component) and para.level > self.level:
                para.complexify()

    def checker(self):
        """
        recursive method for finding all parameters with status FIX and examine their callees
        """

        def isFix(para):
            """
            Checks whether the status of the parameter is FIX 
            """
            if para.getStatus() == 'fix':
                self.log.debug('    - %-*s is fixed! Value is: %s' % (15, para.getName(), str(para.getValue())))
                return True
            else:
                return False
        self.log.debug('AeroTESS FIX: for component: %s' % self.id)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter):
                if isFix(para):
                    ok = False
                    for callee in para['callee']:
                        if not isFix(callee):
                            ok = True
                    if not ok and para['callee'] != []:
                        self.log.warning('AeroTESS CHECK: %s and all his callees are fixed!' % para.longName)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, component) and para.level > self.level:
                para.checker()

    def inputer(self):
        """
        recursive method for finding all parameters with status FIX
        """

        def checkStatus(para):
            """
            Checks whether the status of the parameter is FIX 
            """
            if para.getStatus() == 'fix':
                self.log.info('    - %-*s is fixed! Value is: %s' % (15, para.getName(), str(para.getValue())))
        self.log.info('')
        self.log.info('AeroTESS FIX: for component: %s' % self.id)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter):
                checkStatus(para)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, component) and para.level > self.level:
                para.inputer()

    def sense(self, myAircraft, barPlotsDir, senseFile=None):
        """
        **Do not use**

        This is the recursive child of sensitivity

        Recursive method for finding all parameters and calculating sensitivities

        .. todo:

           after a sensitivity run the calculation of payloadRange Diagramm fails.
           Should check whether parameters are fixed to early!
        """
        import matplotlib
        self.log.info('')
        self.log.info('AeroTESS SENSE: for component: %s' % self.id)
        reload(matplotlib)
        if os.path.isfile('C:\\Dokumente und Einstellungen\\boeh_da\\.matplotlib\\fontList.cache'):
            os.remove('C:\\Dokumente und Einstellungen\\boeh_da\\.matplotlib\\fontList.cache')
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter):
                para.complexify()
                para.sense(myAircraft, barPlotsDir, senseFile)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, component) and para.level > self.level:
                para.sense(myAircraft, barPlotsDir, senseFile)

    def preCalc(self, debug, i, update=False):
        self.log.info('AeroTESS CALC: Iteration %s' % str(i))
        self.calc(discipline=None, update=update)
        if not update:
            self.update(discipline=None)
        if debug:
            self.report()
            raw_input('Press Enter to continue')

    def calc(self, discipline=None, deviationAmplitude=0.0, update=False):
        """
        Will Call the calc'discipline' method for all objects (including self) that own this method
        if discipline = '' all disciplines will be called that are part of the discipline List 
        """
        disciplineList = ['Airport', 'Atmosphere', 'Geometry', 'Mass', 'CoG', 'Inertia', 'Mission', 'Aerodynamic', 'Cabin', 'Crew', 'Propulsion', 'Sizing', 'CPACS', 'Performance', 'DOC', 'Tool', 'Position']
        if discipline == None:
            discipline = disciplineList
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter) or isinstance(para, parameter):
                if para.getDiscipline() in discipline:
                    para.performCalc(deviationAmplitude, update=update)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if hasattr(para, 'level') and issubclass(para.__class__, component):
                if para.level > self.level:
                    para.calc(discipline, deviationAmplitude, update=update)

    def update(self, discipline=None):
        """
        Updates all parameters with their previously calculated values.
        :return:
        """
        disciplineList = ['Airport', 'Atmosphere', 'Geometry', 'Mass', 'CoG', 'Inertia', 'Mission', 'Aerodynamic', 'Cabin', 'Crew', 'Propulsion', 'Sizing', 'CPACS', 'Performance', 'DOC', 'Tool', 'Position']
        if discipline == None:
            discipline = disciplineList
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter) or isinstance(para, parameter):
                if para.getDiscipline() in discipline:
                    para.update()
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if hasattr(para, 'level') and issubclass(para.__class__, component):
                if para.level > self.level:
                    para.update(discipline)

    def cpacsExport(self, CPACSObj):
        """
        This methods exports all parameters nested in the component.
        Nested Components will be called as well.
        cpacsExport takes a CPACSObj that is an object from the CPACS class
        derived from the XML Schema Definition of CPACS
        """
        self.exporter(CPACSObj)

    def exporter(self, CPACSObj):
        """
        **Do not use only for system use**

        This is the recursive child of cpacsExport
        """
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter) or isinstance(para, parameter):
                if issubclass(type(para.getValue()), complex):
                    para.setValue(para.getValue().real)
                    para.realify()
                para.cpacsExport(CPACSObj)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, component) and para.level > self.level:
                _software.export_component(para, CPACSObj)

    def freemind(self, path, withValues=True):
        """
        **Do not use only for system use**

        This is the recursive child of freemindExport
        """
        self.log.debug('AeroTESS MIND: for component: %s' % self.id)
        for para in sorted(self.__dict__, key=str.lower):
            para = getattr(self, para)
            if issubclass(para.__class__, parameter) or isinstance(para, parameter):
                para.freemindExport(path, withValues=withValues)
            if issubclass(para.__class__, component) and para.level > self.level:
                para.freemind(path, withValues=withValues)

    def importer(self, path, TIXIHandle, TIGLHandle):
        """
        do not use for System use only!!!
        Calls the Parameter.cpacsImport or itsself recursively
        """
        for para in self.__dict__:
            para = getattr(self, para)
            if issubclass(para.__class__, parameter) or isinstance(para, parameter):
                try:
                    if para.getStatus() == 'calc':
                        para.cpacsImport(path, TIXIHandle, TIGLHandle)
                        para['status'] = 'calc'
                    elif para.getStatus() != 'fix':
                        para.cpacsImport(path, TIXIHandle, TIGLHandle)
                    elif para.getCpacsPath() != '' or 'Parameter' not in str(inspect.getmodule(para.cpacsImport)):
                        self.log.warning('CPACS Import prevented. Given in toolspecific: %s' % para.longName)
                except TypeError:
                    para.cpacsImport(path)
                    self.log.debug('AeroTESS Import TypeError for Parameter: %s' % para.longName)
            if issubclass(para.__class__, component) and para.level > self.level:
                try:
                    para.importer(path, TIXIHandle, TIGLHandle)
                except TypeError:
                    self.log.debug('AeroTESS Import TypeError for Component: %s' % para.id)

    def guiImport(self, path='.\\cpacs.xml'):
        """
        Looks for parameter in CPACSFile defined by component.discipline.name
        Input Values will be set to 'fix'
        """
        from aerotess.corrected.Lib.GUI.gui import importGUI
        importGUI(self, path)

    def plotter(self, ax):
        """
        Recursive call for the validation of Convergence in AeroTESS
        This method goes through all parameters and collects their history
        The data is then displayed in the ConvergencePlot
        """
        for para in self.__dict__:
            para = getattr(self, para)
            if issubclass(para.__class__, parameter) or isinstance(para, parameter):
                if type(para['history'][0]) == int or (type(para['history'][0]) == float and para['status'] == 'calc' and (para['history'][-1] != 0.0)):
                    x = [py2_div(x, para['history'][-1]) for x in para['history'] if x != 0.0]
                    y = range(len(x))
                    ax.plot(y, x, label=para['name'])
        for para in self.__dict__:
            para = getattr(self, para)
            if issubclass(para.__class__, component) and para.level > self.level:
                para.plotter(ax)
from aerotess.corrected._py3exp_compat import py2_dict_keys
import aerotess.corrected._software as _software
