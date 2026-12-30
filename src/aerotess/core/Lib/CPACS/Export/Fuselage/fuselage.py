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
# Modified by the AeroTESS project (UC3M) for Python 3: see src/aerotess/core/MODIFICATIONS.md
from aerotess.core._py3exp_compat import py2_str, py2_mod
from aerotess.core._py3exp_compat import py2_div
from math import pi
from aerotess.core.Lib.CPACS.cpacs import stringBaseType, fuselageSectionType, fuselageSectionsType, fuselageElementType, fuselageSegmentType, fuselageSegmentsType, positioningsType, fuselageElementsType, pointListXYZVectorType, stringVectorBaseType
from aerotess.core.Lib.CPACS.Export.export import getObjfromXpath, createTransformation, createPositioning
from aerotess.core.Lib.CPACS.Export.Fuselage.profiles import createCircleList, NOSE, CABIN, TAIL
from aerotess.core.Lib.CPACS.Export.enums import FUSE_LOD
rad = py2_div(pi, 180.0)

def createFuselage(CPACSObj, id, dfus, lnose, lcabin, ltail, LoD=0):
    if LoD == FUSE_LOD.NONE:
        return
    cpacsPath = '/cpacs/vehicles/aircraft/model/fuselages/fuselage[' + id + ']'
    myFuse = getObjfromXpath(CPACSObj, cpacsPath)
    strUID = myFuse.get_uID()
    myUID = strUID
    myName = stringBaseType(valueOf_=id)
    myDescr = stringBaseType(valueOf_=strUID)
    myFuse.set_uID(myUID)
    myFuse.set_name(myName)
    myFuse.set_description(myDescr)
    createTransformation(myFuse, 'absGlobal', 0.0, 0.0, 0.0)
    if LoD == FUSE_LOD.A320:
        nose = list(NOSE)
        cabin = list(CABIN)
        tail = list(TAIL)
        cabin.pop(0)
        tail.pop(0)
        createFuselageSections(myFuse, nose, cabin, tail, dfus, strUID, strUID, strUID)
        createFuselagePositionings(myFuse, nose, cabin, tail, lnose, lcabin, ltail, strUID, strUID)
        createFuselageSegments(myFuse, strUID, len(nose) + len(cabin) + len(tail) - 1)
    elif LoD == FUSE_LOD.ZYL:
        mySections = fuselageSectionsType()
        fuseConf = [0.0, 0.0, 0.5, 0.5]
        createFuselageSection(mySections, dfus, fuseConf, 'Circle', strUID + '_Sec1', strUID + '_Sec1', strUID + '_Sec1')
        createFuselageSection(mySections, dfus, fuseConf, 'Circle', strUID + '_Sec2', strUID + '_Sec2', strUID + '_Sec2')
        createFuselageSection(mySections, dfus, fuseConf, 'Circle', strUID + '_Sec3', strUID + '_Sec3', strUID + '_Sec3')
        createFuselageSection(mySections, dfus, fuseConf, 'Circle', strUID + '_Sec4', strUID + '_Sec4', strUID + '_Sec4')
        myFuse.set_sections(mySections)
        myPositionings = positioningsType()
        createPositioning(myPositionings, py2_str(id) + '_Pos1', None, py2_str(id) + '_Sec1', 0.0, 90.0, 0.0, id + '_Pos1')
        createPositioning(myPositionings, py2_str(id) + '_Pos2', py2_str(id) + '_Sec1', py2_str(id) + '_Sec2', lnose, 90.0, 0, id + '_Pos2')
        createPositioning(myPositionings, py2_str(id) + '_Pos3', py2_str(id) + '_Sec2', py2_str(id) + '_Sec3', lcabin, 90.0, 0, id + '_Pos3')
        createPositioning(myPositionings, py2_str(id) + '_Pos4', py2_str(id) + '_Sec3', py2_str(id) + '_Sec4', ltail, 90.0, 0, id + '_Pos4')
        myFuse.set_positionings(myPositionings)
        createFuselageSegments(myFuse, strUID, 3)

def createFuselagePositionings(parent, nose, cabin, tail, lnose, lcabin, ltail, strUID, strName):
    """
    This method is used to create the positioning of the sections of a fuselage.
    It calculates the sweep and length.
    @author: Jonas Jepsen
    @param parent: could be any Type holding a positioningsType. Here [fuselageType]
    @param myRQSi: crosssection data
    @param strUID:  UID of this Positioning [string]
    @param strName: Name of this Positioning [string]
    """
    myPositionings = positioningsType()
    countAll = 0
    for part in [[nose, lnose], [cabin, lcabin], [tail, ltail]]:
        lastPos = 0.0
        for cs in part[0]:
            countAll += 1
            pos = cs[0] * part[1]
            if countAll <= 1:
                createPositioning(myPositionings, strUID + '_Pos' + py2_str(countAll), None, strUID + '_Sec' + py2_str(countAll), pos, 90.0, 0.0, strName + '_Position' + py2_str(countAll))
            else:
                createPositioning(myPositionings, strUID + '_Pos' + py2_str(countAll), strUID + '_Sec' + py2_str(countAll - 1), strUID + '_Sec' + py2_str(countAll), pos - lastPos, 90.0, 0.0, strName + '_Position' + py2_str(countAll))
            lastPos = pos
    parent.set_positionings(myPositionings)

def createFuselageProfile(CPACSObj, profile='Circle'):
    """
    @author: Jonas Jepsen
    """
    cpacsPath = py2_mod('/cpacs/vehicles/profiles/fuselageProfiles/fuselageProfile[%s]', profile)
    myProfile = getObjfromXpath(CPACSObj, cpacsPath)
    pointList = myProfile.get_pointList()
    if pointList is None:
        xVector, yVector, zVector = createCircleList()
        pointList = pointListXYZVectorType()
        x = stringVectorBaseType(mapType='vector', valueOf_=';'.join(xVector))
        y = stringVectorBaseType(mapType='vector', valueOf_=';'.join(yVector))
        z = stringVectorBaseType(mapType='vector', valueOf_=';'.join(zVector))
        pointList.set_x(x)
        pointList.set_y(y)
        pointList.set_z(z)
        myProfile.set_pointList(pointList)
        myProfile.set_name(stringBaseType(valueOf_='Circle Profile'))
        myProfile.set_description(stringBaseType(valueOf_='Profile generated automatically by AeroTESS cpacs-export'))

def createFuselageSection(parent, dfus, cs, ProfUID, UID='FLSec', Name='FLSec', descr='Fuselage Section'):
    """
    Used for generation of a fuselage Section.
    Creates all the sections given through myRQSi.
    @author: Jonas Jepsen
    @param parent: fuselageSectionsType object, fuselageSectionType-objects will be added here
    @param crossSection: only one cross section from PrADO [x_rel,z-dist,height/2,width/2]
    @param ProfUID: the ProfileUID for this section
    @param UID:  UID of this section [string]
    @param Name: Name of this section [string]
    @param descr: Description of this section [string]
    """
    mySection = fuselageSectionType(uID=UID)
    mySection.set_name(stringBaseType(valueOf_=Name))
    mySection.set_description(stringBaseType(valueOf_=descr))
    transZ = cs[1] * dfus
    scaleX = cs[3] * dfus
    scaleZ = cs[2] * dfus
    createTransformation(mySection, 'absGlobal', 0.0, 0.0, transZ, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0)
    myElements = fuselageElementsType()

    def createFuselageElement(parent, sx, sz, profUID, UID='FLElem', Name='FLElem', descr='Fuselage Element'):
        """
        Used for the creation of a fuselage element from PrADO cross section
        @author: Jonas Jepsen
        @param parent: fuselageElementsType object, element will be added here
        @param crossSection: the cross section parameters from PrADO [list] (see myRQS in PrADOlib/Fuselages.py)
        @param profUID: the uID of the used Profile
        @param UID: the UID of this element
        @param Name: Name of this Element [string]
        @param descr: Description of this Element [string]
        """
        myElement = fuselageElementType(uID=UID)
        myElement.set_name(stringBaseType(valueOf_=Name))
        myElement.set_description(stringBaseType(valueOf_=descr))
        myElement.set_profileUID(stringBaseType(valueOf_=profUID))
        createTransformation(myElement, 'absGlobal', 0.0, 0.0, 0.0, 1.0, sx, sz, 0.0, 0.0, 0.0)
        parent.add_element(myElement)
    createFuselageElement(myElements, scaleX, scaleZ, ProfUID, UID + '_Elem' + py2_str(1), Name + '_Elem' + py2_str(1), descr + '_Element' + py2_str(1))
    mySection.set_elements(myElements)
    parent.add_section(mySection)

def createFuselageSections(parent, nose, cabin, tail, dfus, strUID, strName, strDescr):
    """
    Used for generation of fuselage Sections.
    Creates all the sections given through myRQSi.
    @author: Jonas Jepsen
    @param parent: fuselageType object, Sections-object will be added here
    @param confList: cross Sections from PrADO for section configurations
    @param strUID:  UID of Sections [string]
    @param strName: Name of Sections [string]
    @param strDescr: Description of Sections [string]
    """
    mySections = fuselageSectionsType()
    countAll = 0
    for cs in nose:
        countAll += 1
        createFuselageSection(mySections, dfus, cs, 'Circle', strUID + '_Sec' + py2_str(countAll), strName + '_Sec' + py2_str(countAll), strDescr + '_Sec' + py2_str(countAll))
    for cs in cabin:
        countAll += 1
        createFuselageSection(mySections, dfus, cs, 'Circle', strUID + '_Sec' + py2_str(countAll), strName + '_Sec' + py2_str(countAll), strDescr + '_Sec' + py2_str(countAll))
    for cs in tail:
        countAll += 1
        createFuselageSection(mySections, dfus, cs, 'Circle', strUID + '_Sec' + py2_str(countAll), strName + '_Sec' + py2_str(countAll), strDescr + '_Sec' + py2_str(countAll))
    parent.set_sections(mySections)

def createFuselageSegments(parent, parentUID, numOfSeg):
    """
    Used for generation of fuselage Segments.
    Connects two sections to one segment.
    This method assumes, that two sections with contiguous numbers must be connected.
    @author: Jonas Jepsen
    @param parent: fuselageType object, Sections-object will be added here
    @param parentUID:  UID of parent object [string]
    @param numOfSeg: number of Segments to create (must be one less than sections)
    """
    mySegments = fuselageSegmentsType()
    for i in range(numOfSeg):
        myUID = parentUID + '_Seg' + py2_str(i + 1)
        myName = stringBaseType(valueOf_=parentUID + '_Seg' + py2_str(i + 1))
        myDescr = stringBaseType(valueOf_=parentUID + '_Seg' + py2_str(i + 1))
        myFromElem = stringBaseType(valueOf_=parentUID + '_Sec' + py2_str(i + 1) + '_Elem1')
        myToElem = stringBaseType(valueOf_=parentUID + '_Sec' + py2_str(i + 2) + '_Elem1')
        tmpSegment = fuselageSegmentType(uID=myUID, name=myName, description=myDescr, fromElementUID=myFromElem, toElementUID=myToElem)
        mySegments.add_segment(tmpSegment)
    parent.set_segments(mySegments)
