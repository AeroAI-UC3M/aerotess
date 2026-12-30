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
from aerotess.core._py3exp_compat import py2_str
from aerotess.core._py3exp_compat import py2_div
from aerotess.core.Lib.CPACS.cpacs import stringBaseType, componentSegmentsType, componentSegmentType, wingComponentSegmentStructureType, wingSparType, sparPositionsType, sparSegmentsType, sparPositionType, doubleBaseType, sparSegmentType, sparPositionUIDsType, sparCrossSectionType, stringUIDBaseType, materialDefinitionType, capType, webType, wingSkinType, wingStringerType, wingShellType, wingFuelTankBorderType, wingFuelTankGeometryType, wingFuelTankType, wingFuelTanksType, wingRibCrossSectionType, ribRotationType, wingRibsPositioningType, ribCrossingBehaviourType, wingRibsDefinitionType, wingRibsDefinitionsType, integerBaseType, ribIdentificationType, wingFuselageAttachmentType, wingFuselageAttachmentsType, wingWingAttachmentType, wingWingAttachmentsType, wingWingAttachmentElementsType, wingWingAttachmentSparsType, wingWingAttachmentsSparsType
from numpy.ma.core import ceil

def createComponentSegment(parent, parentUID, fromElement='_Sec1_Elem1'):
    """
    Used for generation of componentSegments within a wing
    create numOfComponentSegs in a wing
    @param parent: wingType object, Sections-object will be added here
    @param parentUID:  UID of parent object [string]
    """
    myUID = parentUID + '_Cseg'
    myName = stringBaseType(valueOf_=parentUID + '_CSeg')
    myDescr = stringBaseType(valueOf_=parentUID + '_CSeg')
    myFromElem = stringBaseType(valueOf_=parentUID + fromElement)
    index = py2_str(len(parent.get_sections().get_section()))
    myToElem = stringBaseType(valueOf_=parentUID + '_Sec' + index + '_Elem1')
    myStructure = wingComponentSegmentStructureType()
    myComponentSegments = componentSegmentsType()
    myComponentSegment = componentSegmentType(uID=myUID, name=myName, description=myDescr, fromElementUID=myFromElem, toElementUID=myToElem, structure=myStructure)
    myComponentSegments.add_componentSegment(myComponentSegment)
    parent.set_componentSegments(myComponentSegments)

def createSpars(parent, parentUID, typeOfSeg, etaFus=0.1, etaKink=0.3, cTip=1.0, cRoot=6.0):
    """
    Used for generation of spars within a componentSegment
    @param parent: ComponentSegment object, spars-object will be added here

    @param etaFus:  eta Position at the Fuselage intersection
    @param etaKink: eta Position at the Kink
    @param typeOfSeg: either advDoubleTrapezoid or trapezoid or aileron
    
    .. todo:
    
       Maybe it would be a good idea to catch errors for high values of sweep
       and high kink ratios. For this case the spar maybe out of bounds of the inner wing! 
    """
    mySparPositions = sparPositionsType(None, None, None, None)
    myUID = parentUID + '_Spar'
    if typeOfSeg == 'advDoubletrapezoid':
        distance = cRoot * 0.1
        xsiRoot = py2_div(distance, cRoot)
        xsiTip_front = py2_div(distance, cTip)
        xsiTip_rear = 0.59
        if xsiTip_front >= xsiTip_rear:
            xsiTip_rear = xsiTip_front + 0.1
        if xsiTip_rear > 1.0:
            print('AeroTESS Warning: Rear spar location at the tip is larger than 1. Increase Taper Ratio!!!')
        frontSparLocactions = [[0.0, xsiRoot], [etaFus, xsiRoot], [1.0, xsiTip_front]]
        rearSparLocactions = [[0.0, 0.56], [etaFus, 0.56], [etaKink, 0.6], [1.0, xsiTip_rear]]
    if typeOfSeg == 'strutBracedWing':
        distance = cRoot * 0.1
        xsiRoot = py2_div(distance, cRoot)
        xsiTip_front = py2_div(distance, cTip)
        xsiTip_rear = 0.59
        if xsiTip_front >= xsiTip_rear:
            xsiTip_rear = xsiTip_front + 0.1
        if xsiTip_rear > 1.0:
            print('AeroTESS Warning: Rear spar location at the tip is larger than 1. Increase Taper Ratio!!!')
        frontSparLocactions = [[0.0, xsiRoot], [etaFus, xsiRoot], [1.0, xsiTip_front]]
        rearSparLocactions = [[0.0, 0.56], [etaFus, 0.56], [1.0, xsiTip_rear]]
    if typeOfSeg == 'trapezoid':
        frontSparLocactions = [[0.0, 0.22], [1.0, 0.22]]
        rearSparLocactions = [[0.0, 0.55], [1.0, 0.55]]
    if typeOfSeg == 'strut':
        frontSparLocactions = [[0.0, 0.3], [1.0, 0.3]]
        rearSparLocactions = []
    if typeOfSeg == 'aileron':
        frontSparLocactions = [[0.0, 0.2], [1.0, 0.2]]
        rearSparLocactions = [[0.0, 0.7], [1.0, 0.7]]
    if typeOfSeg == 'flap' or typeOfSeg == 'innerFlap':
        frontSparLocactions = [[0.0, 0.2], [1.0, 0.2]]
        rearSparLocactions = [[0.0, 0.7], [1.0, 0.7]]
    if typeOfSeg == 'spoiler':
        frontSparLocactions = [[0.0, 0.2], [1.0, 0.2]]
        rearSparLocactions = []
    for item in frontSparLocactions:
        x = doubleBaseType(valueOf_=py2_str(item[0]))
        y = doubleBaseType(valueOf_=py2_str(item[1]))
        mySparPostion = sparPositionType(uID=myUID + '_FS_P' + py2_str(frontSparLocactions.index(item)), eta=x, xsi=y)
        mySparPositions.add_sparPosition(mySparPostion)
    if len(rearSparLocactions) != 0:
        for item in rearSparLocactions:
            x = doubleBaseType(valueOf_=py2_str(item[0]))
            y = doubleBaseType(valueOf_=py2_str(item[1]))
            mySparPostion = sparPositionType(uID=myUID + '_RS_P' + py2_str(rearSparLocactions.index(item)), eta=x, xsi=y)
            mySparPositions.add_sparPosition(mySparPostion)
    mySparSegments = sparSegmentsType()
    createSparSegment(mySparSegments, myUID, '_FS', numOfPoints=len(frontSparLocactions), typeOfSeg=typeOfSeg)
    if len(rearSparLocactions) != 0:
        createSparSegment(mySparSegments, myUID, '_RS', numOfPoints=len(rearSparLocactions))
    mySpars = wingSparType(None, None, None, mySparPositions, mySparSegments)
    parent.get_structure().set_spars(mySpars)

def createSparSegment(parent, parentUID, targetUID='FS', material='aluminium7075', numOfPoints=3, typeOfSeg='other'):
    """
    Used for generation of sparSegment within sparSegments
    @param parent: sparSegments, sparSegment will be added here

    @param id:  id of the spar either FS or RS
    @param material: uID of the material to be used
    @param numOfPoint: the number of SparPositions to position the spar
    """
    myUID = parentUID + '' + targetUID
    myName = stringBaseType(valueOf_=myUID)
    myDescr = stringBaseType(valueOf_=myUID)
    mySparPositionUIDs = sparPositionUIDsType()
    for i in range(numOfPoints):
        sparPositionUID = stringUIDBaseType(valueOf_=myUID + '_P' + py2_str(i))
        mySparPositionUIDs.add_sparPositionUID(sparPositionUID)
    if typeOfSeg != 'strut':
        myMaterialUID = stringUIDBaseType(isLink='True', valueOf_=material)
        myThickness = doubleBaseType(valueOf_=py2_str(0.003))
        myMaterial = materialDefinitionType(materialUID=myMaterialUID, thickness=myThickness)
    elif typeOfSeg == 'strut':
        myMaterial = materialDefinitionType(materialUID=stringUIDBaseType(isLink='True', valueOf_='aluminium7075'), thickness=doubleBaseType(valueOf_=py2_str(0.03)))
    myArea = doubleBaseType(valueOf_=py2_str(0.0003))
    myCap = capType(area=myArea, material=myMaterial)
    myRelPos = doubleBaseType(valueOf_=py2_str(0.5))
    myWeb = webType(material=myMaterial, relPos=myRelPos)
    myRotation = doubleBaseType(valueOf_=py2_str(90.0))
    mySparCrossSection = sparCrossSectionType(upperCap=myCap, lowerCap=myCap, web1=myWeb, rotation=myRotation)
    mySpar = sparSegmentType(uID=myUID, name=myName, description=myDescr, sparPositionUIDs=mySparPositionUIDs, sparCrossSection=mySparCrossSection)
    parent.add_sparSegment(mySpar)

def createShell(parent, parentUID, typeOfSeg, thickness=0.003, pitch=0.14):
    """
    Used for generation of wing upper and lower shell within a componentSegment
    @param parent: ComponentSegment object, upper and lower shell-object will be added here

    @param thickness:  thickness of the wing shell
    @param pitch: pitch of the stringers
    @param typeOfSeg: either advDoubleTrapezoid or trapezoid
    """
    if typeOfSeg != 'strut':
        myAlu2024 = materialDefinitionType(materialUID=stringUIDBaseType(isLink='True', valueOf_='aluminium2024'), thickness=doubleBaseType(valueOf_=py2_str(thickness)))
        myAlu7075 = materialDefinitionType(materialUID=stringUIDBaseType(isLink='True', valueOf_='aluminium7075'), thickness=doubleBaseType(valueOf_=py2_str(thickness)))
        mySkin2024 = wingSkinType(material=myAlu2024)
        mySkin7075 = wingSkinType(material=myAlu7075)
        myStringerUp = wingStringerType(stringerStructureUID=stringUIDBaseType(valueOf_='Stringer_WING_up'), angle=doubleBaseType(valueOf_='0.0'), pitch=doubleBaseType(valueOf_=py2_str(pitch)))
        myStringerLow = wingStringerType(stringerStructureUID=stringUIDBaseType(valueOf_='Stringer_WING_low'), angle=doubleBaseType(valueOf_='0.0'), pitch=doubleBaseType(valueOf_=py2_str(pitch)))
        myShell2024 = wingShellType(uID='', skin=mySkin2024, stringer=myStringerLow)
        myShell7075 = wingShellType(uID='', skin=mySkin7075, stringer=myStringerUp)
        parent.get_structure().set_upperShell(myShell7075)
        parent.get_structure().set_lowerShell(myShell2024)
    elif typeOfSeg == 'strut':
        myComp_Long = materialDefinitionType(materialUID=stringUIDBaseType(isLink='True', valueOf_='aluminium7075'), thickness=doubleBaseType(valueOf_=py2_str(thickness)))
        mySkinComp = wingSkinType(material=myComp_Long)
        myShellComp = wingShellType(uID='', skin=mySkinComp)
        parent.get_structure().set_upperShell(myShellComp)
        parent.get_structure().set_lowerShell(myShellComp)

def createRibs(parent, parentUID, typeOfSeg, thickness=0.03, pitch=0.8, nRibs=None, etaFus=0.2, etaEng=0.3, span=17.0, fanDiameter=1.9, etaStrut=0.0, phi25=0.0):
    """
    Used for generation of a ribs definition in the wing 

    @param parent: ComponentSegment object, ribsDefinition will be added here
    @param thickness:  thickness of the ribs
    @param pitch: pitch of the ribs
    @param typeOfSeg: either advDoubleTrapezoid or trapezoid
    """
    myUID = parentUID + '_ribs'
    ribsList = []
    if typeOfSeg.lower() == 'advdoubletrapezoid':
        myName = stringBaseType(valueOf_='wing_ribs')
        myMaterial = materialDefinitionType(materialUID=stringUIDBaseType(valueOf_='aluminium7075'), thickness=doubleBaseType(valueOf_=py2_str(thickness)))
        myCrossSection = wingRibCrossSectionType(material=myMaterial)
        ribReference = stringBaseType(valueOf_=parentUID + '_Spar_FS')
        ribStart = stringBaseType(valueOf_=parentUID + '_Spar_FS')
        ribEnd = stringBaseType(valueOf_=parentUID + '_Spar_RS')
        ribRotation = ribRotationType(ribRotationReference=stringBaseType(valueOf_='globalY'), z=doubleBaseType(valueOf_=py2_str('90.')))
        ribCrossing = ribCrossingBehaviourType(valueOf_='cross')
        etaStart = doubleBaseType(valueOf_='0.0')
        etaEnd = doubleBaseType(valueOf_=py2_str(etaFus))
        innerRibs = doubleBaseType(valueOf_=4)
        ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, numberOfRibs=innerRibs, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        myUID = parentUID + '_ribs_inner'
        ribsList.append(wingRibsDefinitionType(uID=myUID, name=myName, ribsPositioning=ribsPositioning, ribCrossSection=myCrossSection))
        etaPylon = py2_div(py2_div(1.0, 10.0) * fanDiameter, span)
        etaStart = doubleBaseType(valueOf_=py2_str(etaFus + py2_div(pitch, span)))
        etaEnd = doubleBaseType(valueOf_=py2_str(etaEng - etaPylon))
        middleRibs = int(ceil(py2_div((etaEng - etaPylon - etaFus) * span, pitch))) - 1
        if middleRibs < 1:
            middleRibs = 1
        middleRibs = doubleBaseType(valueOf_=middleRibs)
        ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, numberOfRibs=middleRibs, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        myUID = parentUID + '_ribs_engine1'
        ribsList.append(wingRibsDefinitionType(uID=myUID, name=myName, ribsPositioning=ribsPositioning, ribCrossSection=myCrossSection))
        etaEnd = doubleBaseType(valueOf_=py2_str(etaEng + etaPylon))
        pylonRibs = doubleBaseType(valueOf_=py2_str(1))
        ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, numberOfRibs=pylonRibs, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        myUID = parentUID + '_ribs_engine2'
        ribsList.append(wingRibsDefinitionType(uID=myUID, name=myName, ribsPositioning=ribsPositioning, ribCrossSection=myCrossSection))
        etaStart = doubleBaseType(valueOf_=py2_str(etaEng + etaPylon + py2_div(pitch, span)))
        etaEnd = doubleBaseType(valueOf_='0.95')
        ribCrossing = ribCrossingBehaviourType(valueOf_='end')
        ribRotation = ribRotationType(ribRotationReference=stringBaseType(valueOf_='wing_Spar_FS'), z=doubleBaseType(valueOf_='90.'))
        outerRibs = int(ceil(py2_div((0.95 - etaEng + etaPylon) * span, pitch))) - 1
        outerRibs = doubleBaseType(valueOf_=outerRibs)
        ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, numberOfRibs=outerRibs, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        myUID = parentUID + '_ribs_outer'
        ribsList.append(wingRibsDefinitionType(uID=myUID, name=myName, ribsPositioning=ribsPositioning, ribCrossSection=myCrossSection))
    if typeOfSeg.lower() == 'strutbracedwing':
        myName = stringBaseType(valueOf_='wing_ribs')
        myMaterial = materialDefinitionType(materialUID=stringUIDBaseType(valueOf_='aluminium7075'), thickness=doubleBaseType(valueOf_=py2_str(thickness)))
        myCrossSection = wingRibCrossSectionType(material=myMaterial)
        ribReference = stringBaseType(valueOf_=parentUID + '_Spar_FS')
        ribStart = stringBaseType(valueOf_=parentUID + '_Spar_FS')
        ribEnd = stringBaseType(valueOf_=parentUID + '_Spar_RS')
        ribRotation = ribRotationType(ribRotationReference=stringBaseType(valueOf_='globalY'), z=doubleBaseType(valueOf_=py2_str('90.')))
        ribCrossing = ribCrossingBehaviourType(valueOf_='cross')
        etaStart = doubleBaseType(valueOf_='0.0')
        etaEnd = doubleBaseType(valueOf_=py2_str(etaFus))
        innerRibs = doubleBaseType(valueOf_=4)
        ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, numberOfRibs=innerRibs, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        myUID = parentUID + '_ribs_inner'
        ribsList.append(wingRibsDefinitionType(uID=myUID, name=myName, ribsPositioning=ribsPositioning, ribCrossSection=myCrossSection))
        etaStart = doubleBaseType(valueOf_=py2_str(etaFus + py2_div(pitch, span) + phi25 * 0.0002))
        etaEnd = doubleBaseType(valueOf_=py2_str(etaStrut))
        middleRibs = int(ceil(py2_div((etaStrut - etaFus) * span, pitch))) - 1
        middleRibs = doubleBaseType(valueOf_=middleRibs)
        ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, numberOfRibs=middleRibs, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        myUID = parentUID + '_ribs_strut'
        ribsList.append(wingRibsDefinitionType(uID=myUID, name=myName, ribsPositioning=ribsPositioning, ribCrossSection=myCrossSection))
        etaStart = doubleBaseType(valueOf_=py2_str(etaStrut + py2_div(pitch, span)))
        etaEnd = doubleBaseType(valueOf_='0.95')
        ribCrossing = ribCrossingBehaviourType(valueOf_='end')
        ribRotation = ribRotationType(ribRotationReference=stringBaseType(valueOf_='wing_Spar_FS'), z=doubleBaseType(valueOf_=py2_str('90.')))
        outerRibs = int(ceil(py2_div((0.95 - etaStrut) * span, pitch))) - 1
        outerRibs = doubleBaseType(valueOf_=outerRibs)
        ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, numberOfRibs=outerRibs, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        myUID = parentUID + '_ribs_outer'
        ribsList.append(wingRibsDefinitionType(uID=myUID, name=myName, ribsPositioning=ribsPositioning, ribCrossSection=myCrossSection))
    if typeOfSeg.lower() == 'strut':
        myName = stringBaseType(valueOf_='strut_ribs')
        myMaterial = materialDefinitionType(materialUID=stringUIDBaseType(valueOf_='aluminium7075'), thickness=doubleBaseType(valueOf_=py2_str(thickness)))
        myCrossSection = wingRibCrossSectionType(material=myMaterial)
        ribReference = stringBaseType(valueOf_='leadingEdge')
        ribStart = stringBaseType(valueOf_='leadingEdge')
        ribEnd = stringBaseType(valueOf_='trailingEdge')
        ribRotation = ribRotationType(ribRotationReference=stringBaseType(valueOf_='globalY'), z=doubleBaseType(valueOf_=py2_str('90.')))
        ribCrossing = ribCrossingBehaviourType(valueOf_='cross')
        etaStart = doubleBaseType(valueOf_=py2_str(0.0))
        etaEnd = doubleBaseType(valueOf_=py2_str(1.0))
        middleRibs = doubleBaseType(valueOf_=5.0)
        ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, numberOfRibs=middleRibs, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        myUID = parentUID + '_ribs'
        ribsList.append(wingRibsDefinitionType(uID=myUID, name=myName, ribsPositioning=ribsPositioning, ribCrossSection=myCrossSection))
    if typeOfSeg.lower() == 'aileron':
        myName = stringBaseType(valueOf_='aileron_ribs')
        myMaterial = materialDefinitionType(materialUID=stringUIDBaseType(valueOf_='aluminium7075'), thickness=doubleBaseType(valueOf_=py2_str(thickness)))
        myCrossSection = wingRibCrossSectionType(material=myMaterial)
        etaStart = doubleBaseType(valueOf_='0.')
        etaEnd = doubleBaseType(valueOf_='1.')
        ribReference = stringBaseType(valueOf_=parentUID + '_Spar_FS')
        ribStart = stringBaseType(valueOf_='leadingEdge')
        ribEnd = stringBaseType(valueOf_='trailingEdge')
        ribRotation = ribRotationType(ribRotationReference=stringBaseType(valueOf_='globalY'), z=doubleBaseType(valueOf_=py2_str('90.')))
        ribCrossing = ribCrossingBehaviourType(valueOf_='cross')
        if nRibs is None:
            ribSpacing = doubleBaseType(valueOf_=pitch)
            ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, spacing=ribSpacing, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        else:
            nRibs = doubleBaseType(valueOf_=nRibs)
            ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, numberOfRibs=nRibs, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        ribsList.append(wingRibsDefinitionType(uID=myUID, name=myName, ribsPositioning=ribsPositioning, ribCrossSection=myCrossSection))
    if typeOfSeg.lower() == 'trapezoid':
        myName = stringBaseType(valueOf_='trapezoid_ribs')
        myMaterial = materialDefinitionType(materialUID=stringUIDBaseType(valueOf_='aluminium7075'), thickness=doubleBaseType(valueOf_=py2_str(thickness)))
        myCrossSection = wingRibCrossSectionType(material=myMaterial)
        etaStart = doubleBaseType(valueOf_='0.')
        etaEnd = doubleBaseType(valueOf_='1.')
        ribReference = stringBaseType(valueOf_=parentUID + '_Spar_FS')
        ribStart = stringBaseType(valueOf_='leadingEdge')
        ribEnd = stringBaseType(valueOf_='trailingEdge')
        ribRotation = ribRotationType(ribRotationReference=stringBaseType(valueOf_='globalY'), z=doubleBaseType(valueOf_=py2_str('90.')))
        ribCrossing = ribCrossingBehaviourType(valueOf_='cross')
        middleRibs = doubleBaseType(valueOf_=5.0)
        ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, numberOfRibs=middleRibs, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        ribsList.append(wingRibsDefinitionType(uID=myUID, name=myName, ribsPositioning=ribsPositioning, ribCrossSection=myCrossSection))
    if typeOfSeg.lower() == 'flap' or typeOfSeg.lower() == 'innerflap':
        myName = stringBaseType(valueOf_='flap_ribs')
        myMaterial = materialDefinitionType(materialUID=stringUIDBaseType(valueOf_='aluminium7075'), thickness=doubleBaseType(valueOf_=py2_str(thickness)))
        myCrossSection = wingRibCrossSectionType(material=myMaterial)
        etaStart = doubleBaseType(valueOf_='0.')
        etaEnd = doubleBaseType(valueOf_='1.')
        ribReference = stringBaseType(valueOf_=parentUID + '_Spar_FS')
        ribStart = stringBaseType(valueOf_='leadingEdge')
        ribEnd = stringBaseType(valueOf_='trailingEdge')
        ribRotation = ribRotationType(ribRotationReference=stringBaseType(valueOf_='globalY'), z=doubleBaseType(valueOf_=py2_str('90.')))
        ribCrossing = ribCrossingBehaviourType(valueOf_='cross')
        if nRibs is None:
            ribSpacing = doubleBaseType(valueOf_=pitch)
            ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, spacing=ribSpacing, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        else:
            nRibs = doubleBaseType(valueOf_=nRibs)
            ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, numberOfRibs=nRibs, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        ribsList.append(wingRibsDefinitionType(uID=myUID, name=myName, ribsPositioning=ribsPositioning, ribCrossSection=myCrossSection))
    if typeOfSeg.lower() == 'spoiler':
        myName = stringBaseType(valueOf_='spoiler_ribs')
        myMaterial = materialDefinitionType(materialUID=stringUIDBaseType(valueOf_='aluminium7075'), thickness=doubleBaseType(valueOf_=py2_str(thickness)))
        myCrossSection = wingRibCrossSectionType(material=myMaterial)
        etaStart = doubleBaseType(valueOf_='0.')
        etaEnd = doubleBaseType(valueOf_='1.')
        ribReference = stringBaseType(valueOf_='leadingEdge')
        ribStart = stringBaseType(valueOf_='leadingEdge')
        ribEnd = stringBaseType(valueOf_='trailingEdge')
        ribRotation = ribRotationType(ribRotationReference=stringBaseType(valueOf_='globalY'), z=doubleBaseType(valueOf_=py2_str('90.')))
        ribCrossing = ribCrossingBehaviourType(valueOf_='cross')
        if nRibs is None:
            ribSpacing = doubleBaseType(valueOf_=pitch)
            ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, spacing=ribSpacing, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        else:
            nRibs = doubleBaseType(valueOf_=nRibs)
            ribsPositioning = wingRibsPositioningType(ribReference=ribReference, etaStart=etaStart, etaEnd=etaEnd, ribStart=ribStart, ribEnd=ribEnd, numberOfRibs=nRibs, ribCrossingBehaviour=ribCrossing, ribRotation=ribRotation)
        ribsList.append(wingRibsDefinitionType(uID=myUID, name=myName, ribsPositioning=ribsPositioning, ribCrossSection=myCrossSection))
    myRibsDefinitions = wingRibsDefinitionsType(None, None, None, ribsList)
    parent.get_structure().set_ribsDefinitions(myRibsDefinitions)

def createTanks(parent, parentUID, targetUID='tank1', typeOfSeg='advDoubletrapezoid', nRib='2'):
    """
    Used for generation of a wing tank

    @param parent: ComponentSegment object, wing fuel tank will be added here. 
    @param typeOfSeg: either advDoubleTrapezoid or trapezoid
    @param iRib: index of Rib in wing_ribs ribDefinition
    """
    tanks = []
    if typeOfSeg == 'advDoubletrapezoid':
        myUID = parentUID + '_tank_inner'
        myName = stringBaseType(valueOf_=myUID)
        front = wingFuelTankBorderType(sparUID=stringUIDBaseType(valueOf_=parentUID + '_Spar_FS'))
        outer = wingFuelTankBorderType(ribDefinitionUID=stringUIDBaseType(valueOf_='wing_ribs_inner'), ribNumber=integerBaseType(valueOf_=py2_str(4)))
        rear = wingFuelTankBorderType(sparUID=stringUIDBaseType(valueOf_=parentUID + '_Spar_RS'))
        myGeometry = wingFuelTankGeometryType(border=[front, outer, rear])
        tanks.append(wingFuelTankType(uID=myUID, name=myName, geometry=myGeometry))
        myUID = parentUID + '_tank_middle'
        myName = stringBaseType(valueOf_=myUID)
        inner = outer
        front = wingFuelTankBorderType(sparUID=stringUIDBaseType(valueOf_=parentUID + '_Spar_FS'))
        outer = wingFuelTankBorderType(ribDefinitionUID=stringUIDBaseType(valueOf_='wing_ribs_engine2'), ribNumber=integerBaseType(valueOf_=py2_str(1)))
        rear = wingFuelTankBorderType(sparUID=stringUIDBaseType(valueOf_=parentUID + '_Spar_RS'))
        myGeometry = wingFuelTankGeometryType(border=[inner, front, outer, rear])
        tanks.append(wingFuelTankType(uID=myUID, name=myName, geometry=myGeometry))
        myUID = parentUID + '_tank_outer'
        myName = stringBaseType(valueOf_=myUID)
        inner = outer
        front = wingFuelTankBorderType(sparUID=stringUIDBaseType(valueOf_=parentUID + '_Spar_FS'))
        outer = wingFuelTankBorderType(ribDefinitionUID=stringUIDBaseType(valueOf_=parentUID + '_ribs_outer'), ribNumber=integerBaseType(valueOf_=py2_str(nRib)))
        rear = wingFuelTankBorderType(sparUID=stringUIDBaseType(valueOf_=parentUID + '_Spar_RS'))
        myGeometry = wingFuelTankGeometryType(border=[inner, front, outer, rear])
        tanks.append(wingFuelTankType(uID=myUID, name=myName, geometry=myGeometry))
    if typeOfSeg == 'strutBracedWing':
        myUID = parentUID + '_tank_inner'
        myName = stringBaseType(valueOf_=myUID)
        front = wingFuelTankBorderType(sparUID=stringUIDBaseType(valueOf_=parentUID + '_Spar_FS'))
        outer = wingFuelTankBorderType(ribDefinitionUID=stringUIDBaseType(valueOf_='wing_ribs_inner'), ribNumber=integerBaseType(valueOf_=py2_str(4)))
        rear = wingFuelTankBorderType(sparUID=stringUIDBaseType(valueOf_=parentUID + '_Spar_RS'))
        myGeometry = wingFuelTankGeometryType(border=[front, outer, rear])
        tanks.append(wingFuelTankType(uID=myUID, name=myName, geometry=myGeometry))
        myUID = parentUID + '_tank_middle'
        myName = stringBaseType(valueOf_=myUID)
        inner = outer
        front = wingFuelTankBorderType(sparUID=stringUIDBaseType(valueOf_=parentUID + '_Spar_FS'))
        outer = wingFuelTankBorderType(ribDefinitionUID=stringUIDBaseType(valueOf_='wing_ribs_outer'), ribNumber=integerBaseType(valueOf_=py2_str(1)))
        rear = wingFuelTankBorderType(sparUID=stringUIDBaseType(valueOf_=parentUID + '_Spar_RS'))
        myGeometry = wingFuelTankGeometryType(border=[inner, front, outer, rear])
        tanks.append(wingFuelTankType(uID=myUID, name=myName, geometry=myGeometry))
        myUID = parentUID + '_tank_outer'
        myName = stringBaseType(valueOf_=myUID)
        inner = outer
        front = wingFuelTankBorderType(sparUID=stringUIDBaseType(valueOf_=parentUID + '_Spar_FS'))
        outer = wingFuelTankBorderType(ribDefinitionUID=stringUIDBaseType(valueOf_=parentUID + '_ribs_outer'), ribNumber=integerBaseType(valueOf_=py2_str(nRib)))
        rear = wingFuelTankBorderType(sparUID=stringUIDBaseType(valueOf_=parentUID + '_Spar_RS'))
        myGeometry = wingFuelTankGeometryType(border=[inner, front, outer, rear])
        tanks.append(wingFuelTankType(uID=myUID, name=myName, geometry=myGeometry))
    myTanks = wingFuelTanksType(wingFuelTank=tanks)
    parent.set_wingFuelTanks(myTanks)

def createWingFuselageAttachment(parent, parentUID, targetUID='fuselage', typeOfSeg='advDoubletrapezoid'):
    if typeOfSeg == 'advDoubletrapezoid':
        toFuselageUID = stringUIDBaseType(valueOf_=targetUID)
        rib1 = ribIdentificationType(ribDefinitionUID=stringUIDBaseType(valueOf_='wing_ribs_inner'), ribNumber=integerBaseType(valueOf_=py2_str(4)))
        wingFuselageAttachment = wingFuselageAttachmentType(rib1=rib1)
    if typeOfSeg == 'strut':
        toFuselageUID = stringUIDBaseType(valueOf_=targetUID)
        rib1 = ribIdentificationType(ribDefinitionUID=stringUIDBaseType(valueOf_='strut_ribs'), ribNumber=integerBaseType(valueOf_=py2_str(1)))
        wingFuselageAttachment = wingFuselageAttachmentType(rib1=rib1)
    wingFuselageAttachments = wingFuselageAttachmentsType(wingFuselageAttachment=[wingFuselageAttachment])
    parent.set_wingFuselageAttachments(wingFuselageAttachments)

def createWingWingAttachment(parent, parentUID, targetUID='wing_Cseg', typeOfSeg='strut'):
    if typeOfSeg == 'strut':
        toComponentSegmentUID = stringUIDBaseType(valueOf_=targetUID)
        fromElementUID = stringUIDBaseType(valueOf_='strut_Sec3_Elem1')
        toElementUID = stringUIDBaseType(valueOf_='wing_Sec3_Elem1')
        elements = wingWingAttachmentElementsType(fromElementUID=fromElementUID, toElementUID=toElementUID)
        fromSparUID = stringUIDBaseType(valueOf_='strut_Spar_FS')
        toSparUID = stringUIDBaseType(valueOf_='wing_Spar_FS')
        sparAttachment = wingWingAttachmentSparsType(fromSparUID=fromSparUID, toSparUID=toSparUID)
        sparAttachments = wingWingAttachmentsSparsType(sparAttachment=[sparAttachment])
        upperShellAttachment = stringUIDBaseType(valueOf_='upperShell')
        lowerShellAttachment = stringUIDBaseType(valueOf_='lowerShell')
        wingWingAttachment = wingWingAttachmentType(toComponentSegmentUID=toComponentSegmentUID, elements=elements, sparAttachments=sparAttachments, upperShellAttachment=upperShellAttachment, lowerShellAttachment=lowerShellAttachment)
    elif typeOfSeg == 'ttail':
        toComponentSegmentUID = stringUIDBaseType(valueOf_=targetUID)
        fromElementUID = stringUIDBaseType(valueOf_='htp_Sec1_Elem1')
        toElementUID = stringUIDBaseType(valueOf_='vtp_Sec2_Elem1')
        elements = wingWingAttachmentElementsType(fromElementUID=fromElementUID, toElementUID=toElementUID)
        fromSparUID = stringUIDBaseType(valueOf_='htp_Spar_FS')
        toSparUID = stringUIDBaseType(valueOf_='vtp_Spar_FS')
        FS_sparAttachment = wingWingAttachmentSparsType(fromSparUID=fromSparUID, toSparUID=toSparUID)
        fromSparUID = stringUIDBaseType(valueOf_='htp_Spar_RS')
        toSparUID = stringUIDBaseType(valueOf_='vtp_Spar_RS')
        RS_sparAttachment = wingWingAttachmentSparsType(fromSparUID=fromSparUID, toSparUID=toSparUID)
        sparAttachments = wingWingAttachmentsSparsType(sparAttachment=[FS_sparAttachment, RS_sparAttachment])
        upperShellAttachment = stringUIDBaseType(valueOf_='upperShell')
        lowerShellAttachment = stringUIDBaseType(valueOf_='lowerShell')
        wingWingAttachment = wingWingAttachmentType(toComponentSegmentUID=toComponentSegmentUID, elements=elements, sparAttachments=sparAttachments, upperShellAttachment=upperShellAttachment, lowerShellAttachment=lowerShellAttachment)
    wingWingAttachments = wingWingAttachmentsType(wingWingAttachment=[wingWingAttachment])
    parent.set_wingWingAttachments(wingWingAttachments)
