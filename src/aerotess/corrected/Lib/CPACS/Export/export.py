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
from aerotess.corrected._py3exp_compat import py2_str, py2_mod
from aerotess.corrected._py3exp_compat import py2_div
from math import cos, pi
from os import remove
ListType = list
import re
from lxml.etree import Element as lxmlElement
from aerotess.corrected.Lib.CPACS.cpacs import doubleBaseType, pointType, pointAbsRelType, transformationType, stringBaseType, positioningType, parse, pointListType, profileGeometryType
from aerotess.corrected.Lib.Log.log import zeroLogger
import aerotess.corrected.Lib.TIXI.tixi as tixiLib

def cpacsExport(component, path='.\\cpacs.xml'):
    """
    This function exports the given component to the file given by the path parameter.
    @author: Jonas Jepsen
    @param component: component for export
    @param path: path to export file
    """
    log = zeroLogger('cpacsExport')
    log.info('')
    log.info('##############################################################################')
    log.info('AeroTESS CPACS Export to %s' % path)
    log.info('##############################################################################')
    try:
        remove(path)
    except:
        pass
    outfile = open(path, 'w')
    outfile.writelines(['<cpacs></cpacs>'])
    outfile.close()
    CPACSObj = parse(path)
    component.cpacsExport(CPACSObj)
    _software.prune_dependents(CPACSObj, log)
    outfile = open(path, 'w')
    CPACSObj.export(outfile, 0)
    outfile.close()
    log.info('AeroTESS CPACS EXPORT: done.')

def resultExport(component, path, componentWise=True):
    """
    This function exports the given component to the file given by the path parameter.
    @author: Jonas Jepsen
    @param component: component for export
    @param path: path to export file
    """
    log = zeroLogger('resultExport')
    log.info('')
    log.info('##############################################################################')
    log.info('AeroTESS Result Export to %s' % path)
    log.info('##############################################################################')
    try:
        remove(path)
    except:
        pass
    outfile = open(path, 'w')
    for para in component.getParameters(componentWise):
        if hasattr(para, 'resultExport'):
            para.resultExport(outfile)
    outfile.close()
    log.info('AeroTESS RESULT EXPORT: done.')

def resultToolspecExport(component, path):
    """
    Exports marked parameters into AeroTESS's toolspecific results node.
    @param component: should be the aircraft component
    """
    log = zeroLogger('resultToolspecExport')
    log.info('')
    log.info('##############################################################################')
    log.info('AeroTESS Result Toolspecific Export to %s' % path)
    log.info('##############################################################################')
    TIXIHandle = tixiLib.openTIXI(path)
    for para in component.getParameters():
        if not para['exportTS']:
            continue
        compPathBase = '/cpacs/toolspecific/aerotess/results/components/component'
        compPath = compPathBase + py2_mod('[name="%s"]', para.parent.id)
        discPathBase = compPath + '/disciplines/discipline'
        discPath = discPathBase + py2_mod('[name="%s"]', para['discipline'])
        paraPathBase = discPath + '/parameters/parameter'
        paraPath = paraPathBase + py2_mod('[name="%s"]', para.getName())
        exists = tixiLib.checkElement(TIXIHandle, compPath)
        if not exists:
            tixiLib.buildTree(TIXIHandle, compPath + '/name')
            tixiLib.addText(TIXIHandle, compPathBase + '[last()]/name', para.parent.id)
        exists = tixiLib.checkElement(TIXIHandle, discPath)
        if not exists:
            tixiLib.buildTree(TIXIHandle, discPath + '/name')
            tixiLib.addText(TIXIHandle, discPathBase + '[last()]/name', para['discipline'])
        exists = tixiLib.checkElement(TIXIHandle, paraPath)
        if not exists:
            tixiLib.buildTree(TIXIHandle, paraPath + '/name')
            tixiLib.addText(TIXIHandle, paraPathBase + '[last()]/name', para.getName())
        tixiLib.setText(TIXIHandle, paraPath + '/value', para.getValue())
    tixiLib.saveXML(path, TIXIHandle)
    tixiLib.closeXML(TIXIHandle)
    log.info('AeroTESS RESULT TOOLSPECIFIC EXPORT: done.')

def buildElement(Obj, el, uID=''):
    """
    This function builds an attribute object with the given name $el.
    If the element has a uID it will be set to the passed value.
    
    **AeroTESS 0.3**
    Inserted a second node here, as the new version(2.4c) of generateDS seems to generate a buildChildren function
    that heavily relies on the value
    Daniel 

    @author: Jonas Jepsen
    @param Obj: object where the element will be created
    @param el: name of the element/attribute
    @param uID: the uID of the element
    @return: returns the created element 
    """
    node = lxmlElement(el)
    Obj.buildChildren(node, node, el)
    if el == 'global':
        ret_Obj = getattr(Obj, 'global_')
    else:
        ret_Obj = getattr(Obj, el)
    if isinstance(ret_Obj, ListType):
        ret_Obj = ret_Obj[-1]
    if hasattr(ret_Obj, 'uID'):
        ret_Obj.uID = uID
    else:
        pass
    return ret_Obj

def evalUID(el):
    """
    this function evaluates the uID_part of an element
    In other words; it splits the uID and the element name where possible.
    (example 'wing[htp]'returns 'htp', 'wing')
    @author: Jonas Jepsen
    @param el: xpath-element (like 'wing[htp]')
    @return: index, el (like 'htp','wing' )
    @note: this function works with uIDs that contain alphanumeric characters or an underscore [a-zA-Z0-9_]
    """
    uid = ''
    m = re.search('(?<=\\[)\\w+', el)
    if m is not None:
        uid = m.group(0)
        el = el.replace('[' + uid + ']', '')
    return (uid, el)

def getObjfromXpath(CPACSObj, xpath):
    """
    This function gets the CPACSObject to a certain xpath.
    If no uID is given, it gets the first element at xpath.
    @author: Jonas Jepsen
    @param CPACSObj: the CPACSObject 
    @param xpath: the xpath of the wanted object.
    @return: the found Object at xpath in CPACSObj
    """

    def getByUID(Obj, lastObj, el, uID):
        """
        This function finds the element with the given uID in the given list.
        If it can't find an element with the right uID a new element with the given uID will be created and appended to the list.
        @author: Jonas Jepsen
        @param Obj: the list of elements (el)
        @param lastObj: the Object which is parent to the list.
        @param el: the "code" of the element (is used to identify the type of the element).
        @param uID: the uID of the wanted element.
        @return: the wanted object
        """
        found = False
        for i in range(len(Obj)):
            try:
                if Obj[i].get_uID() == uID:
                    Obj = Obj[i]
                    found = True
                    break
            except AttributeError:
                print('noUID available')
                print('If you see this, there is something wrong with the getObjfromXpath-function!!!')
        if not found:
            Obj = buildElement(lastObj, el, uID)
        return Obj

    def getByIndex(Obj, lastObj, el, numUID):
        """
        This function gets the object to an element by a given index FROM A LIST of objects.
        If the index exceeds the list entries new elements up to the needed index will be created.
        @author: Jonas Jepsen
        @param Obj: the list of elements (el)
        @param lastObj: the Object which is parent to the list.
        @param el: the "code" of the element (is used to identify the type of the element).
        @param numUID: element index
        @return: the wanted object
        """
        try:
            if cmp(numUID, len(Obj)) <= 0:
                Obj = Obj[numUID - 1]
            else:
                diff = numUID - 1 - len(Obj)
                for i in range(diff):
                    buildElement(lastObj, el)
                buildElement(lastObj, el)
                if cmp(numUID, len(Obj)) != 0:
                    print('WARNING: the index of the added element (', Obj[len(Obj) - 1], ') is', len(Obj), 'which differs from the given index (uID)', uID_part)
                Obj = Obj[len(Obj) - 1]
        except IndexError:
            print('Accessing element via uID failed. Index out of bound!')
        return Obj

    def getNew(Obj, lastObj, el, uID=''):
        """
        This function creates a new element in an empty list.
        At this stage it does not matter whether the element has a uID attribute,
        because that is covered in the buildElement-function.
        @author: Jonas Jepsen
        @param Obj: the list of elements (el)
        @param lastObj: the Object which is parent to the list.
        @param el: the "code" of the element (is used to identify the type of the element).
        @param uID: the uID of the wanted element.
        @return: the wanted object
        """
        buildElement(lastObj, el, uID)
        Obj = Obj[len(Obj) - 1]
        if not hasattr(Obj, 'uID'):
            pass
        else:
            pass
        return Obj

    def getFirst(Obj, lastObj, el, uID=''):
        """
        This function gets the first element of a list.
        If the list is empty a new element is created.
        @author: Jonas Jepsen
        @param Obj: the list of elements (el)
        @param lastObj: the Object which is parent to the list.
        @param el: the "code" of the element (is used to identify the type of the element).
        @param uID: the uID of the wanted element.
        @return: the wanted object
        """
        if len(Obj) == 0:
            buildElement(lastObj, el, uID)
        Obj = Obj[0]
        return Obj
    split = xpath.split('/')
    Obj = CPACSObj
    lastObj = Obj
    for el in split:
        uID, el = evalUID(el)
        if el == '' or el == 'cpacs':
            continue
        if el == 'global':
            el = 'global_'
        if not hasattr(Obj, el):
            print('FAILURE: element', Obj, 'has no attribute', el, xpath)
            print('Check CPACS documentation, or update schema and cpacslib')
            exit(0)
        else:
            lastObj = Obj
            Obj = getattr(Obj, el)
            if Obj is None:
                if el == 'global_':
                    Obj = buildElement(lastObj, 'global', uID)
                else:
                    Obj = buildElement(lastObj, el, uID)
            elif isinstance(Obj, ListType):
                try:
                    if uID == '':
                        Obj = getFirst(Obj, lastObj, el, uID)
                        pass
                    else:
                        numUID = int(uID)
                        Obj = getByIndex(Obj, lastObj, el, numUID)
                except:
                    Obj = getByUID(Obj, lastObj, el, uID)
            else:
                pass
    return Obj

def createHeader(myWing, id):
    """
    this function creates the header information in myWing
    @author: Jonas Jepsen
    @param myWing: CPACS wing object
    @param id: the wings id
    @return: strUID, the uID (in string form) of the wing
    """
    strUID = myWing.get_uID()
    myUID = strUID
    myName = stringBaseType(valueOf_=id)
    myDescr = stringBaseType(valueOf_=strUID)
    myWing.set_uID(myUID)
    myWing.set_name(myName)
    myWing.set_description(myDescr)
    return strUID

def createTransformation(parent, refType='absGlobal', tx=0.0, ty=0.0, tz=0.0, sx=1.0, sy=1.0, sz=1.0, rx=0.0, ry=0.0, rz=0.0):
    """
    This Method is used for creation in Transformation Element build up from pointTypes for Translation, Scaling and Rotation
    Note that in CPACS 1.0 Translation should be of Type pointAbsRelType Due to TIGL issues this feature is still unabled inside the cpacslib.py
    @author: Jonas Jepsen
    @param parent: should be any Type holding a TransformationType
    @param tx, ty, tz, sx, sy, sz, rx, ry, rz:Translation, Scaling and Rotation   
    """
    myTranslation = pointAbsRelType(refType=refType, x=doubleBaseType(valueOf_=py2_str(tx)), y=doubleBaseType(valueOf_=py2_str(ty)), z=doubleBaseType(valueOf_=py2_str(tz)))
    myScaling = pointType(x=doubleBaseType(valueOf_=py2_str(sx)), y=doubleBaseType(valueOf_=py2_str(sy)), z=doubleBaseType(valueOf_=py2_str(sz)))
    myRotation = pointType(x=doubleBaseType(valueOf_=py2_str(rx)), y=doubleBaseType(valueOf_=py2_str(ry)), z=doubleBaseType(valueOf_=py2_str(rz)))
    myTransformation = transformationType(scaling=myScaling, rotation=myRotation, translation=myTranslation)
    parent.set_transformation(myTransformation)

def createPositioning(parent, uID, fromID, toID, length, sweep, dihedral, name):
    """
    Create a positioning for Fuselage Elements
    parent Element should be of PositioningsType 
    from ID must not be given, if None then element is placed relative to origin
    uID will be saved as "positioning"+uID
    @author: Jonas Jepsen
    """
    mytoID = stringBaseType(valueOf_=toID)
    myName = stringBaseType(valueOf_=name)
    myLength = doubleBaseType(valueOf_=py2_str(length))
    mySweep = doubleBaseType(valueOf_=py2_str(sweep))
    myDihedral = doubleBaseType(valueOf_=py2_str(dihedral))
    if fromID is not None:
        myfromID = stringBaseType(valueOf_=fromID)
        myPositioning = positioningType(uID=uID, name=myName, length=myLength, sweepAngle=mySweep, dihedralAngle=myDihedral, fromSectionUID=myfromID, toSectionUID=mytoID)
    else:
        myPositioning = positioningType(uID=uID, name=myName, length=myLength, sweepAngle=mySweep, dihedralAngle=myDihedral, toSectionUID=mytoID)
    parent.add_positioning(myPositioning)

def createPoint(parent, x, y, z=None):
    """
    Methods builds a Point from PointType and adds it to parent
    @author: Jonas Jepsen
    @param parent: parent element (i.e. pointListType)
    @param x: X-Coordinate
    @param y: Y-Coordinate  
    @param z: Z-Coordinate, default is NONE
    """
    xP = doubleBaseType(valueOf_=py2_str(x))
    yP = doubleBaseType(valueOf_=py2_str(0.0))
    zP = doubleBaseType(valueOf_=py2_str(y))
    if z is None:
        myPoint = pointType(x=xP, y=yP)
    else:
        zP = doubleBaseType(valueOf_=py2_str(z))
        myPoint = pointType(x=xP, y=yP, z=zP)
    parent.add_point(myPoint)

def calcLength(sweep, dihedral, dy):
    """ 
    Method calculates lenght for the positioning from sweep, dihedral and the x-distance.
    @author: Jonas Jepsen
    @param sweep: sweep angle [in degrees]
    @param dihedral: dihedral angle [in degrees]
    @param dy: distance to the next section (along y-axis)
    @return: length
    """
    length = py2_div(py2_div(dy, cos(py2_div(dihedral, 180.0) * pi)), cos(py2_div(sweep, 180.0) * pi))
    return length

def createPointList(pointList):
    myPointList = pointListType()
    for [xvalue, yvalue] in pointList:
        x = doubleBaseType(valueOf_=py2_str(xvalue))
        y = doubleBaseType(valueOf_=py2_str(yvalue))
        z = doubleBaseType(valueOf_=py2_str(0.0))
        myPoint = pointType(x=x, y=y, z=z)
        myPointList.add_point(myPoint)
    return myPointList

def createProfilefromList(myAirfoils, pointList, uID):
    """
    Used for generation of Wing Profile from a simple 2D List
    @param myAirfoils: wingAirfoils object, Profile will be added here
    @param pointList: the pointlist of the profile
    @param uID: the uID for the profile
    @todo: allow overwriting existing airfoil with same uID
    @note: for now this function always creates a new airfoil
    """
    myPointList = createPointList(pointList)
    name = stringBaseType(valueOf_='Name' + uID)
    descripton = stringBaseType(valueOf_='Profile generated automatically by cpacs-export')
    myAirfoils.add_wingAirfoil(profileGeometryType(uID=uID, name=name, description=descripton, pointList=myPointList))
from aerotess.corrected._py3exp_compat import cmp
import aerotess.corrected._software as _software
