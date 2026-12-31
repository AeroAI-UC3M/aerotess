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
from numpy import array, complex128, float64
import inspect
import sys
import random
import aerotess.corrected
from aerotess.corrected.Handler.Exceptions import ValueNotCalculatedError
from aerotess.corrected.Lib.Log.log import zeroLogger
from aerotess.corrected.Handler.Types import zeroComplex
if sys.platform == 'win32':
    splitter = '\\'
else:
    splitter = '/'

class parameter(dict):
    """
    **Superclass for all Parameters**
    
    A parameter holds the design knowledge in AeroTESS. All parameters in the model need to inherit this class.
    
    Each parameter holds several attributes: 
    
    * value
      
      The value of the parameter in the corresponding unit. 
      
    * factor
    
      Each parameter can hold a factor. These technology 
      factors can be used to 
      calibrate the calculation or introduce technologies 
      not directly modelled in AeroTESS.
      
    * unit
    
      The unit of the parameter. Although units can be arbitrary strings, AeroTESS tries to stick to SI-units.
      
    * status
    
      The status of a parameter influences the actions taken during the calculation. It can have different values: 
      
        * **fixed** by user input, may not be changed during the calculation 
        * *init* the parameter was not altered during the calculation
        * calc the parameter was calculated 
      
    * cpacsPath
    
      The cpacsPath is an optional attribute. If it is given value will be imported/exported to the respective location in CPACS. 
    
    For the methods of parameter see the following documentation. Please note that some of these routines maybe overwritten.  
    """
    doAdjacence = True
    doCalleeCalc = False
    doCallerCalc = False
    isComplex = False
    resultList = []

    def __init__(self, value=0.0, unit='', status='init', doc='Default Doc', factor=1.0, cpacsPath='', name='', parent=None, discipline=None, upperBound=None, lowerBound=None, **kwargs):

        def setname(me):
            """
            Returns the name of the parameter from its type definition
            """
            return str(type(me)).split("'")[1].split('.')[-1]

        def setparent(me):
            """
            finds the parent component from the caller frames
            This will only work if a parameter is constructed from a component
            not from a toplevel script
            first frame is this function
            second is the constructor of the parameter
            third is the component
            """
            try:
                frame = inspect.currentframe().f_back.f_back.f_back.f_locals
            except:
                me.log.warning('AeroTESS CONSTRUCTOR: Could not find parent for : %s: ' % me.getName())
            try:
                caller = frame['self']
            except:
                caller = None
                me.log.warning('AeroTESS CONSTRUCTOR: Could not find parent for : %s: ' % me.getName())
            if issubclass(type(caller), aerotess.corrected.Handler.Component.component):
                return caller
            else:
                try:
                    frame = inspect.currentframe().f_back.f_back.f_locals
                except:
                    me.log.warning('AeroTESS CONSTRUCTOR: Could not find parent for : %s: ' % me.getName())
                try:
                    caller = frame['self']
                except:
                    me.log.warning('AeroTESS CONSTRUCTOR: Could not find parent for : %s: ' % me.getName())
                if issubclass(type(caller), aerotess.corrected.Handler.Component.component):
                    return caller
        self.log = zeroLogger(setname(self))
        self.parent = parent
        self['value'] = value
        self['calcValue'] = None
        self['unit'] = unit
        self['status'] = status
        self['doc'] = doc
        self['factor'] = factor
        self['cpacsPath'] = cpacsPath
        self['caller'] = []
        self['callee'] = []
        self['history'] = []
        self['history'].append(self['value'])
        if name is '':
            name = setname(self)
        self['name'] = name
        self['stdDeviation'] = None
        self['devFactor'] = random.gauss(0.0, 1.0)
        self['exportTS'] = False
        self['lowerBound'] = lowerBound
        self['upperBound'] = upperBound
        if discipline is None:
            try:
                discipline = inspect.stack()[1][1].split(splitter)[-2]
            except IndexError:
                self.log.debug('AeroTESS could not set discipline for: %s' % self['name'])
        self['discipline'] = discipline
        try:
            self.longName = self.parent.id + '.' + self['name']
        except AttributeError:
            self.log.debug('AeroTESS could not set longname for parameter %s, probabaly no parent defined' % self.getName())
            self.longName = self['name']
        self.count = 0

    def __str__(self):
        return '%s = %s' % (self['name'], self['value'])

    def copy(self, parent):
        """
        Returns a copy of the current parameter.
        """
        new_parameter = self.__class__(self)
        new_parameter.parent = parent
        return new_parameter

    def getStringRepresentation(self):
        dependencies = ', '.join([str(par) for par in self['callee']])
        return '%s = %s;\t(%s)' % (self['name'], self['value'], dependencies)

    def restrictToBounds(self, value):
        too_small = False
        too_big = False
        if self['lowerBound'] is not None and value < self['lowerBound']:
            too_small = True
        if self['lowerBound'] is not None and value > self['upperBound']:
            too_big = True

    def performCalc(self, deviationAmplitude, update=False):
        """
        Calls the calc method and saves the result in a separate attribute.
        The calculated value is only transfered to the actual value when the update method is called.

        :param update:
        :return:
        """
        try:
            if not self.getStatus() == 'fix':
                self['calcValue'] = self.getValue()
                self.corrected_kept = True
                value = self.calc()
                if value is not None:
                    try:
                        value *= 1.0
                    except TypeError:
                        self.log.debug('AeroTESS MATH: Type Error when applying the factor to: %s.' % self.longName)
                    try:
                        if deviationAmplitude != 0.0 and self.hasDeviation():
                            devFactor = deviationAmplitude * self.getDeviationFactor()
                            delta = devFactor * self.getDeviation() * value
                            value += delta
                    except TypeError:
                        self.log.debug('AeroTESS MATH: Type Error when applying the deviation to: %s.' % self.longName)
                    self['calcValue'] = value
                    self.corrected_kept = False
                    if update:
                        self.update()
        except ValueError:
            self.log.debug('AeroTESS MATH: Error in the calculation of: %s' % self.longName)
        except ZeroDivisionError:
            self.log.debug('AeroTESS MATH: Zero Division Error in the calculation of: %s' % self.longName)
        except RuntimeWarning:
            self.log.debug('AeroTESS MATH: Runtime Warning in the calculation of: %s' % self.longName)
        except TypeError:
            self.log.debug('AeroTESS MATH: Type Error in the calculation of2: %s' % self.longName)
        except OverflowError as e:
            self.log.debug('########### %s, %s, %s' % (e, self.longName, self['value']))

    def update(self):
        """
        Moves the value from 'calcValue' to 'value'.
        An exception is raised if calcValue is None.
        :return:
        """
        if self.getStatus() == 'fix':
            self.log.debug('Parameter %s is fixed and will not be updated.' % self.longName)
        elif self['calcValue'] is None:
            self.log.debug('Parameter %s has not been calculated. It will NOT be updated!' % self.longName)
        else:
            _physics.store_kept(self) if getattr(self, 'corrected_kept', False) else self.setValueCalc(self['calcValue'])
        self['calcValue'] = None

    def help(self):
        """
        Returns a help String similar to Matlab
        """
        try:
            result = '%1.6f' % self['value']
        except:
            result = str(self['value'])
        try:
            next_result = '%1.6f' % self['calcValue']
        except:
            next_result = str(self['calcValue'])
        self.log.info('AeroTESS HELP: %-*s in [%-*s], value: %-*s, discipline: %-*s, status: %-*s, calcValue: %-*s, converged: %-*s' % (30, str(self.longName), 5, str(self['unit']), 15, result, 15, self['discipline'], 10, self['status'], 10, next_result, 10, self.checkConvergence()))

    def getUnit(self):
        """
        Returns the unit of the parameter
        """
        return self['unit']

    def getName(self):
        """
        Returns the name of the parameter
        """
        return self['name']

    def getFactor(self):
        """
        Returns the technology factor of the parameter
        """
        return self['factor']

    def getDiscipline(self):
        """
        Returns the discipline of the parameter
        """
        return self['discipline']

    def getStatus(self):
        """
        Returns the statur of the parameter
        """
        return self['status']

    def getCpacsPath(self):
        """
        Returns the cpacs Path of the parameter
        """
        return self['cpacsPath']

    def getHistory(self):
        """
        Returns the calculation history of the parameter
        """
        return self['history']

    def getValue(self):
        """
        The function getValue returns the value of a parameter. 
        
        If the doAdjacence switch is set to true it tries to resolve the dependencies in the code, 
        i.e. it logs which parameter tries to execute getValue(). If a parameter triggers getValue
        this means that it relies on a parameter for the calculation. 
        
        This information is very important for a designer. E.g. If you look up a book and try to 
        find information how to calculate the wings reference area this is easy. Just look up the page.
        But if you want to find out which parameter is influenced by the wing area you have to 
        look through all pages of the book and find out if the wing area is used in a formula. 
        
        * Caller
        
          A Caller is a parameter that call's for it's own calculation of this value, 
          i.e. it is on the left hand side of the equation
          
        * Callee
        
          A Callee is called by this parameter, i.e. it is on the right hand side of the equation
        
        """
        if parameter.doAdjacence:
            frame = inspect.currentframe()
            caller = frame.f_back.f_locals
            try:
                caller = caller['self']
            except:
                pass
            if issubclass(type(caller), parameter):
                appendCaller = True
                for item in self['caller']:
                    if caller.longName == item.longName:
                        appendCaller = False
                if appendCaller or len(self['caller']) == 0:
                    self['caller'].append(caller)
                appendCallee = True
                for item in caller['callee']:
                    if item.longName == self.longName:
                        appendCallee = False
                if appendCallee or len(caller['callee']) == 0:
                    if not caller.longName == self.longName:
                        caller['callee'].append(self)
        if type(self['value']) in (float, int, array):
            return self['value']
        if type(self['value']) in (zeroComplex, complex):
            return self['value'].real
        else:
            return self['value']

    def getComplexValue(self):
        """
        This function returns a complex version of the value if possible
        """
        self.complexify()
        return self['value']

    def getDeviation(self):
        return self['stdDeviation']

    def getDeviationFactor(self):
        """
        Factor which is multiplied with the standard deviation.
        Percentage of standard deviation to be applied.
        """
        return self['devFactor']

    def hasDeviation(self):
        return self['stdDeviation'] != None

    def setUnit(self, unit=''):
        """
        Sets the unit of the parameter
        """
        self['unit'] = unit
        return self['unit']

    def setName(self, name=''):
        """
        Sets the unit of the parameter
        """
        self['name'] = name
        return self['name']

    def setFactor(self, factor=''):
        """
        Sets the technology factor for a parameter. 
        
        If factor is not unity it will be applied to the value directly
        """
        self['factor'] = factor
        if factor != 1.0 and False:
            self.setValue(self['value'] * factor)
        return self['factor']

    def setDiscipline(self, discipline=''):
        """
        Sets the unit of the parameter
        """
        self['discipline'] = discipline
        return self['discipline']

    def setStatus(self, status=''):
        """
        Sets the status of the parameter
        """
        self['status'] = status
        return self['status']

    def setCpacsPath(self, cpacsPath=''):
        """
        Sets the cpacsPath of the parameter
        """
        self['cpacsPath'] = cpacsPath
        return self['cpacsPath']

    def setHistory(self, history=''):
        """
        Sets the history of the parameter
        """
        self['history'] = history
        return self['history']

    def setDeviation(self, stdDeviation):
        """
        Sets the standard deviation of the parameter
        """
        self['stdDeviation'] = stdDeviation

    def setDeviationFactor(self, value):
        """
        Factor which is multiplied with the standard deviation.
        Percentage of standard deviation to be applied.
        """
        self['devFactor'] = value

    def setValue(self, value=''):
        """
        Sets the value for a parameter!
        
        The behaviour of this function is dependent on the parameter.isComplex switch
        If isComplex is true all values need to be converted to zeroComplex. 
        If isComplex is false value should only have a real part 
        """
        import numpy as np
        if not parameter.isComplex:
            try:
                if np.isnan(value):
                    value = 0.0
            except:
                isnan = False
            if type(value) == complex or type(value) == zeroComplex or type(value) == complex or (type(value) == np.complex128):
                self['value'] = value.real
            elif type(value) == np.float64:
                self['value'] = float(value)
            else:
                self['value'] = value
        else:
            try:
                self['value'] = zeroComplex(value)
            except ValueError:
                self.log.error('AeroTESS Complex: Could not transfer the value for %s to zeroComplex Type. Value is: %s' % (self.longName, str(value)))
        return self['value']

    def setValueFix(self, value=0.0):
        """
        This method is called to enter a value to a parameter and fix it, 
        so that it can not be changed during a calculation. A User Input is a good example
        application of this function:
        
        * parameter["value"] will be set to the given value 
        * parameter["status"] will be set to 'fix'
        """
        self['status'] = 'fix'
        try:
            self.setValue(value * 1.0)
        except TypeError:
            self.setValue(value)
            self.log.debug('AeroTESS setValue: Could not apply factor to paramter: %s' % self.longName)
        return self['value']

    def setValueCalc(self, value=0.0):
        """
        Each calc() function of a parameter will use this method to store its result. setValueCalc will not 
        overwrite the value of a parameter that has the status 'fix'
        
        If the status of the parameter unequals 'fix' then this method will set the status to 'calc'
        
        Furthermore, this method adds the value to the parameter's calculation history so that 
        convergence checks can be run.  
        """
        if not cmp(self.getStatus(), 'fix') == 0:
            try:
                self.setValue(value * self['factor'])
            except TypeError:
                self.setValue(value)
                self.log.debug('AeroTESS setValue: Could not apply factor to paramter: %s' % self.longName)
            self.setStatus('calc')
            if type(value) == float or type(value) == int or type(value) == float64:
                self.getHistory().append(self['value'])
            elif type(value) == zeroComplex or type(value) == complex or type(value) == complex128:
                self.getHistory().append(self['value'])
            elif type(value) == str:
                pass
            else:
                self.log.warning('WARNING: Could not recognize variable type (%s) for variable %s. Calculation might not converge!' % (type(value), self.longName))
        return self['value']

    def complexify(self):
        """
        Tries to convert the own value to a zeroComplex value
        is necessary for the complex-step calculation of the sensitivities
        """
        try:
            self['value'] = zeroComplex(self['value'])
            parameter.isComplex = True
        except ValueError:
            self.log.debug('AeroTESS COMPLEX: could not convert %s to zeroComplex, value is: %s' % (self.longName, str(self['value'])))
            return False

    def realify(self):
        """
        Tries to convert the own value to a real value
        is necessary for the complex-step calculation of the sensitivities
        """
        if type(self['value']) != str:
            try:
                self['value'] = self['value'].real
                parameter.isComplex = False
            except ValueError as AttributeError:
                self.log.debug('AeroTESS REAL: could not convert %s to real, value is: %s' % (self.longName, str(self['value'])))

    def checkConvergence(self):
        """
        Checks whether the parameter seems to have converged
        it will be checked whether the value has changed more than 10-5% from the last calculation 
        """
        if self.getStatus() == 'fix' or self.getStatus() == 'init':
            return True
        if type(self.getHistory()[-1]) == zeroComplex:
            this = self.getHistory()[-1].real
        elif type(self.getHistory()[-1]) == float:
            this = self.getHistory()[-1]
        elif type(self.getHistory()[-1]) == int or type(self.getHistory()[-1]) == str:
            return True
        else:
            this = 0.0
        if this != 0.0 and len(self.getHistory()) > 2:
            if type(self.getHistory()[-2]) == zeroComplex:
                last = self.getHistory()[-2].real
            elif type(self.getHistory()[-2]) == float:
                last = self.getHistory()[-2]
            else:
                self.log.warning('unexpected type of history value: %s' % type(self.getHistory()[-2]))
                last = self.getHistory()[-2]
            check = last / this - 1.0
            if abs(check) < 1e-05:
                self.getHistory().append(self.getHistory()[-1])
                return True
            else:
                self.log.debug('    - %-*s last values were: %-*s, %-*s, %-*s \trelative change: %-*s' % (40, self.longName, 15, self.getHistory()[-1], 15, self.getHistory()[-2], 15, self.getHistory()[-3], 5, str(check)))
                return False
        else:
            return True

    def calc(self):
        """
        Each parameter will overwrite this method with it's own calculation methods
        
        Strictly, speaking the method could also throw a warning if called
        """
        return self.getValue()

    def freemindExport(self, path, depth=3, withValues=True):
        """
        Creates a Mindmap from caller and callee entries and exports it
        """
        from aerotess.corrected.Lib.Freemind.freemind import zeroNode
        myNode = zeroNode(self, withValues=withValues, initial=True)
        if not cmp(self.getStatus(), 'fix') == 0:
            myNode.appendNodes(self, depth, withValues=withValues)
        myNode.appendLeftNodes(self, withValues=withValues)
        myNode.createMindMap(path)

    def sense(self, myAircraft, barPlotsDir, senseFile=None, doc=False, name=''):
        """
        Create a sensitivity plot
        @param senseFile: file handle
        """
        from aerotess.corrected.Lib.Sensitivity.sensitivity import createSenseBar, writeSenseToFile, calcSensitivities
        parameter.isComplex = True
        self.complexify()
        try:
            names, ups, lows = calcSensitivities(self, myAircraft)
            createSenseBar(self, names, ups, lows, barPlotsDir, doc, name)
            if senseFile != None:
                writeSenseToFile(senseFile, self, names, ups, lows)
        except TypeError as e:
            self.log.warning('AeroTESS SENSE: Sensitivity of %s could not be calculated due to the following error: %s' % (self.longName, str(e)))

    def cpacsExport(self, CPACSObj):
        """
        this methods exports self.value to self.cpacsPath in path 
        cpacsPath must be filled
        path is an optional argument for the output
        Additionally, all values are parsed into the resultList so that they can be exported later on
        """
        from aerotess.corrected.Lib.CPACS.Export.export import getObjfromXpath
        if self.getCpacsPath() != '':
            para = getObjfromXpath(CPACSObj, self.getCpacsPath())
            para.set_valueOf_(py2_str(self.getValue()))
            self.log.debug('AeroTESS EXPORT: %s = %s exported to %s' % (self.longName, para.get_valueOf_(), self.getCpacsPath()))
        try:
            if type(self.getValue()) == str:
                parameter.resultList.append(str(self.longName + "='" + str(self.getValue()) + "';\n"))
            else:
                parameter.resultList.append(str(self.longName + '=' + py2_str(self.getValue()) + ';\n'))
        except Exception as e:
            print(e)

    def resultExport(self, fileHandle):
        """
        writes all entries from the resultList into aerotess.m file
        """
        value = None
        if issubclass(type(self.getValue()), complex):
            value = self.getValue().real
        else:
            value = self.getValue()
        resultLine = None
        if type(self.getValue()) == str:
            resultLine = str(self.longName + "='" + str(value) + "';\n")
        else:
            resultLine = str(self.longName + '=' + py2_str(value) + ';\n')
        fileHandle.write(resultLine)

    def cpacsImport(self, path='.\\cpacs.xml', TIXIHandle=None, TIGLHandle=None):
        """
        TIXI and TIGL Handle should be given, to save some valueable time
        Imports self.cpacsPath from path
        Input Values will be set to 'fix' 
        """
        from aerotess.corrected.Lib.TIXI.tixi import openTIXI, getText
        if not TIXIHandle:
            TIXIHandle = openTIXI(path)
        if self.getCpacsPath() != '':
            retVal = getText(TIXIHandle, self.getCpacsPath())
            if retVal is not None and retVal is not '':
                try:
                    self.setValueFix(_software.literal(retVal))
                    self.importSuccess()
                except NameError:
                    self.setValueFix(retVal)
                    self.importSuccess()
                except SyntaxError:
                    self.setValueFix(retVal)
                    self.importSuccess()
            else:
                self.importError()

    def createDoc(self, myAircraft, parentFolder):
        """
        Creates a structured Text File so that the documentation can be created
        """
        from aerotess.corrected.Lib.Sphinx.createParameterDoc import createParameterDoc
        createParameterDoc(self, myAircraft, parentFolder)

    def importError(self):
        """
        gets Triggered if an Import Fails
        """
        if self.getCpacsPath() != '':
            self.log.debug('AeroTESS TIXI: %-*s could not be fetched from path:%s' % (19, self.parent.id + '.' + self.getName(), self.getCpacsPath()))

    def importSuccess(self):
        """
        gets Triggered if an Import succeeds
        """
        if self.getCpacsPath() == '':
            cpacs = 'own import routine'
        else:
            cpacs = self.getCpacsPath()
        self.log.debug('AeroTESS TIXI: %-*s read. Value equals: %-*s %s Import from: %s' % (19, self.parent.id + '.' + self.getName(), 10, self.getValue(), self.getUnit(), cpacs))

    def monkeyPatch(self, routine='new one'):
        """
        prints a warning after a monkey patch
        """
        self.log.debug('AeroTESS CALC: %-*s monkey-patched. Calc routine replaced by %s' % (19, self.parent.id + '.' + self.getName(), routine))
from aerotess.corrected._py3exp_compat import cmp
import aerotess.corrected._software as _software
import aerotess.corrected._physics as _physics
