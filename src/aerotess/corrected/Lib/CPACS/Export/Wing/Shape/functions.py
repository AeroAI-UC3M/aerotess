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
from aerotess.corrected.Lib.CPACS.Export.Wing.Shape.profiles import NACA0009, NACA653218
from aerotess.corrected.Lib.CPACS.Export.export import getObjfromXpath, createTransformation
from aerotess.corrected.Lib.CPACS.cpacs import stringBaseType, wingSectionsType, wingSegmentsType, wingSegmentType, wingSectionType, wingElementsType, wingElementType, stringVectorBaseType, pointListXYZVectorType

def createWingAirfoil(CPACSObj):
    cpacsPath = '/cpacs/vehicles/profiles/wingAirfoils/wingAirfoil[NACA0009]'
    myAirfoil = getObjfromXpath(CPACSObj, cpacsPath)
    pointList = myAirfoil.get_pointList()
    if pointList is None:
        pointList = pointListXYZVectorType()
        xVector = []
        yVector = []
        zVector = []
        for x, y in NACA0009[::-1]:
            xVector.append(py2_str(x))
            yVector.append(py2_str(0.0))
            zVector.append(py2_str(y))
        x = stringVectorBaseType(mapType='vector', valueOf_=';'.join(xVector))
        y = stringVectorBaseType(mapType='vector', valueOf_=';'.join(yVector))
        z = stringVectorBaseType(mapType='vector', valueOf_=';'.join(zVector))
        pointList.set_x(x)
        pointList.set_y(y)
        pointList.set_z(z)
        myAirfoil.set_pointList(pointList)
        myAirfoil.set_name(stringBaseType(valueOf_='NACA0009 Airfoil'))
        myAirfoil.set_description(stringBaseType(valueOf_='Profile generated automatically by AeroTESS cpacs-export'))
    cpacsPath = '/cpacs/vehicles/profiles/wingAirfoils/wingAirfoil[NACA653218]'
    myAirfoil = getObjfromXpath(CPACSObj, cpacsPath)
    pointList = myAirfoil.get_pointList()
    if pointList is None:
        pointList = pointListXYZVectorType()
        xVector = []
        yVector = []
        zVector = []
        for x, y in NACA653218[::-1]:
            xVector.append(py2_str(x))
            yVector.append(py2_str(0.0))
            zVector.append(py2_str(y))
        x = stringVectorBaseType(mapType='vector', valueOf_=';'.join(xVector))
        y = stringVectorBaseType(mapType='vector', valueOf_=';'.join(yVector))
        z = stringVectorBaseType(mapType='vector', valueOf_=';'.join(zVector))
        pointList.set_x(x)
        pointList.set_y(y)
        pointList.set_z(z)
        myAirfoil.set_pointList(pointList)
        myAirfoil.set_name(stringBaseType(valueOf_='NACA653218 Airfoil'))
        myAirfoil.set_description(stringBaseType(valueOf_='Profile generated automatically by AeroTESS cpacs-export'))

def createWingSection(parent, thickness, tx, ty, tz, sx, sy, sz, rx, ry, rz, AirfUID, maxT, UID='WSec', Name='WSec', descr='Wing Section'):
    """
    Used for generation of a wing Section.
    Creates all the sections given through myQSi.
    @param parent: wingSectionsType object, wingSectionType-objects will be added here
    @param crossSection: only one cross section from PrADOs R1GEO**i (with ** as F,HL,SL,WL and i as wingindex)
    @param AirfUID: the AirfoilUID for this section
    @param maxT: the max profile thickness of this section
    @param UID:  UID of this section [string]
    @param Name: Name of this section [string]
    @param descr: Description of this section [string]
    """
    mySection = wingSectionType(uID=UID)
    mySection.set_name(stringBaseType(valueOf_=Name))
    mySection.set_description(stringBaseType(valueOf_=descr))
    createTransformation(mySection, 'absGlobal', tx, ty, tz, sx, sy, sz, rx, ry, rz)
    myElements = wingElementsType()

    def createWingElement(parent, tx, ty, tz, sx, sy, sz, rx, ry, rz, AirfUID, UID='WElem', Name='WElem', descr='Wing Element'):
        """
        Used for the creation of a wing element from PrADO cross section
        @param parent: wingElementsType object, element will be added here
        @param crossSection: the cross section parameters from PrADO [list] (see myFQS in PrADOlib/Wings.py)
        @param AirfUID: the uID of the used Profile
        @param UID: the UID of this element
        @param Name: Name of this Element [string]
        @param descr: Description of this Element [string]
        """
        myElement = wingElementType(uID=UID)
        myElement.set_name(stringBaseType(valueOf_=Name))
        myElement.set_description(stringBaseType(valueOf_=descr))
        myElement.set_airfoilUID(stringBaseType(valueOf_=AirfUID))
        createTransformation(myElement, 'absGlobal', tx, ty, tz, sx, sy, sz, rx, ry, rz)
        parent.add_element(myElement)
    createWingElement(myElements, 0.0, 0.0, 0.0, 1.0, 1.0, thickness, 0.0, 0.0, 0.0, AirfUID, UID + '_Elem' + str(1), Name + '_Elem' + str(1), descr + '_Element' + str(1))
    mySection.set_elements(myElements)
    parent.add_section(mySection)

def createWingSections(parent, myQSi, ProfUIDs, maxTs, strUID, strName, strDescr):
    """
    Used for generation of wing Sections.
    Creates all the sections given through myQSi.
    @param parent: wingType object, Sections-object will be added here
    @param myQSi: cross Sections from PrADOs R1GEO**i (with ** as F,HL,SL,WL and i as wingindex)
    @param ProfUIDs: list of ProfileUIDs in the same order as cross sections in myQSi
    @param maxTs: list of max profile thickness in the same order as cross sections in myQSi
    @param strUID:  UID of Sections [string]
    @param strName: Name of Sections [string]
    @param strDescr: Description of Sections [string]
    """
    mySections = wingSectionsType()
    countAll = 0
    for cs in myQSi:
        countAll += 1
        createWingSection(mySections, cs, ProfUIDs[countAll - 1], maxTs[countAll - 1], strUID + '_Sec' + py2_str(countAll), strName + '_Sec' + py2_str(countAll), strDescr + '_Sec' + py2_str(countAll))
    parent.set_sections(mySections)

def createWingSegments(parent, parentUID, numOfSeg):
    """
    Used for generation of wing Segments.
    Connects two sections to one segment.
    This method assumes, that two sections with contiguous numbers must be connected.
    @param parent: wingType object, Sections-object will be added here
    @param parentUID:  UID of parent object [string]
    @param numOfSeg: number of Segments to create (must be one less than sections)
    """
    mySegments = wingSegmentsType()
    for i in range(numOfSeg):
        myUID = parentUID + '_Seg' + str(i + 1)
        myName = stringBaseType(valueOf_=parentUID + '_Seg' + str(i + 1))
        myDescr = stringBaseType(valueOf_=parentUID + '_Seg' + str(i + 1))
        myFromElem = stringBaseType(valueOf_=parentUID + '_Sec' + str(i + 1) + '_Elem1')
        myToElem = stringBaseType(valueOf_=parentUID + '_Sec' + str(i + 2) + '_Elem1')
        tmpSegment = wingSegmentType(uID=myUID, name=myName, description=myDescr, fromElementUID=myFromElem, toElementUID=myToElem)
        mySegments.add_segment(tmpSegment)
    parent.set_segments(mySegments)
