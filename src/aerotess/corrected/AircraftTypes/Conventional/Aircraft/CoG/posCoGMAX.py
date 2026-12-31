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
from aerotess.corrected._py3exp_compat import py2_div
import time
import numpy as np
from aerotess.corrected.Handler.Parameter import parameter

class posCoGMAX(parameter):
    """
    The maximum x position of the center of gravity of the aircraft.
    It is calculated considering different combinations of fuel and payload.
    
    :Unit: [m]
    
    :Author: Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis
    """

    def __init__(self, value=0.0, unit='', parent='', cpacsPath=''):
        super(posCoGMAX, self).__init__(value=value, unit='m', doc=self.__doc__, status='init', parent=parent, cpacsPath=cpacsPath)
        self.posCoG_fuel = [10.0]
        self.m_PAX = [10.0]
        self.posCoGMIN_fuel_pay0 = [10.0]
        self.posCoGMIN_fuel_pay = [10.0]
        self.posCoGMAX_fuel_pay0 = [10.0]
        self.posCoGMAX_fuel_pay = [10.0]
        self.m_TOW_fuel_pay = [10.0]

    def cpacsExport(self, CPACSObj):
        """
        This method overwrites the cpacsExport method of parameter.

        This method will create the certification cases for CPACS
        """
        from aerotess.corrected.Lib.CPACS.Export.export import getObjfromXpath
        from aerotess.corrected.Lib.CPACS.cpacs import doubleBaseType, pointListType, pointType, weightAndBalanceCaseType, stringVectorBaseType

        def createPointList(nparray):
            """
            create a point list for each cog location

            This method is currently without use, as long as there is no update to CPACS 2.2.1
            """
            myPointList = pointListType()
            zero = doubleBaseType(valueOf_='0.')
            for item in nparray.tolist():
                newPoint = pointType(x=doubleBaseType(valueOf_=py2_str(item)), y=zero, z=zero)
                myPointList.add_point(newPoint)
            return myPointList

        def createVectorPointList(nparray):
            """
            create a point list for each cog location
            """
            myPointList = pointListType()
            x = '; '.join((py2_str(x) for x in nparray.tolist()))
            zeros = np.zeros(nparray.shape)
            y = '; '.join((py2_str(y) for y in zeros.tolist()))
            newPoint = pointType(x=doubleBaseType(valueOf_=str(x)), y=doubleBaseType(valueOf_=y), z=doubleBaseType(valueOf_=y))
            myPointList.add_point(newPoint)
            return myPointList
        cpacsPath = '/cpacs/vehicles/aircraft/model/analyses/weightAndBalance/certificationCases'
        myCertificationCases = getObjfromXpath(CPACSObj, cpacsPath)
        massVector = stringVectorBaseType(valueOf_='; '.join((py2_str(mass) for mass in self.m_TOW_fuel_pay.tolist())))
        forwardPoints = createVectorPointList(self.posCoGMIN_fuel_pay0)
        rearwardPoints = createVectorPointList(self.posCoGMAX_fuel_pay0)
        forwardCertificationCase = weightAndBalanceCaseType(uID='cc_forwardLocations', coG=forwardPoints, mass=massVector)
        rearwardCertificationCase = weightAndBalanceCaseType(uID='cc_rearwardLocations', coG=rearwardPoints, mass=massVector)
        myCertificationCases.add_certificationCase(forwardCertificationCase)
        myCertificationCases.add_certificationCase(rearwardCertificationCase)

    def createWeightAndBalance(self):
        """
        Calculates the position-matrix of the center of gravity for different tank and PAX combinations.
        """
        mTOM = self.parent.mTOM.getValue()
        mTOM = mTOM.real
        lcockpit = self.parent.fuselage.lcockpit.getValue()
        lcabin = self.parent.fuselage.lcabin.getValue()
        oEM = self.parent.oEM.getValue()
        oEM = oEM.real
        MoEM = self.parent.posCoGOEM.getValue() * oEM
        maxLoad = mTOM - oEM
        mCargo = self.parent.payload.mCargo.getValue()
        MCargo = self.parent.fuselage.posCoG.getValue() * mCargo
        mfuelMAXCWT = self.parent.fuel.mFuelMAXcenterWT.getValue()
        mfuelMAXIWT = self.parent.fuel.mFuelMAXinnerWT.getValue()
        mfuelMAXOWT = self.parent.fuel.mFuelMAXouterWT.getValue()
        mfuelMAXTT = self.parent.fuel.mFuelMAXTT.getValue()
        posCoGCWT = self.parent.fuel.posCoGcenterWT.getValue()
        posCoGIWT = self.parent.fuel.posCoGinnerWT.getValue()
        posCoGOWT = self.parent.fuel.posCoGouterWT.getValue()
        posCoGTT = self.parent.fuel.posCoGTT.getValue()
        mSinglePax = self.parent.payload.mSinglePax.getValue()
        nPaxR = int(self.parent.fuselage.nPaxR.getValue())
        nRow = int(self.parent.fuselage.nRow.getValue())
        xPitch = py2_div(lcabin, nRow)
        nPaxRodd = nPaxR % 2
        nLoadCases = int(nRow * (nPaxR // 2 + nPaxR % 2))
        nLoads = nPaxR // 2
        seatMatrix = lcockpit + np.arange(nRow) * xPitch
        paxMatrix = np.tri(nLoadCases, nRow) * 2.0
        for i in range(nLoads - 1):
            nextLoad = np.tri(nLoadCases - (i + 1) * nRow, nRow) * 2.0
            zero = np.zeros((nRow * (i + 1), nRow))
            paxMatrix = paxMatrix + np.vstack((zero, nextLoad))
        if nPaxRodd > 0.0:
            i += 1
            nextLoad = np.tri(nLoadCases - (i + 1) * nRow, nRow)
            zero = np.zeros((nRow * (i + 1), nRow))
            paxMatrix = paxMatrix + np.vstack((zero, nextLoad))
        paxMatrix = np.vstack((np.zeros(nRow), paxMatrix))
        frontToBack = paxMatrix * mSinglePax
        backToFront = np.fliplr(frontToBack)
        nTanks = 4
        tankCoG = [posCoGOWT, posCoGIWT, posCoGCWT, posCoGTT]
        maxFuel = [mfuelMAXOWT, mfuelMAXIWT, mfuelMAXCWT, mfuelMAXTT]
        tankMatrix = np.vstack((np.zeros(nTanks), np.tri(nTanks, nTanks)))
        for i in range(nLoadCases):
            tankMatrix = np.vstack((tankMatrix, np.zeros(nTanks), np.tri(nTanks, nTanks)))
        fuelMatrix = tankMatrix * maxFuel
        frontToBack_OutToCenter = np.hstack((np.repeat(frontToBack, nTanks + 1, axis=0), fuelMatrix))
        backToFront_OutToCenter = np.hstack((np.repeat(backToFront, nTanks + 1, axis=0), fuelMatrix))
        for i in np.where(frontToBack_OutToCenter.sum(axis=1) > maxLoad)[0]:
            for j in range(nTanks):
                if frontToBack_OutToCenter[i, :].sum() - maxLoad <= 0.0:
                    break
                elif frontToBack_OutToCenter[i, :].sum() - maxLoad > maxFuel[j]:
                    frontToBack_OutToCenter[i, nRow + j] = 0.0
                    backToFront_OutToCenter[i, nRow + j] = 0.0
                else:
                    frontToBack_OutToCenter[i, nRow + j] = frontToBack_OutToCenter[i, nRow + j] - (frontToBack_OutToCenter[i, :].sum() - maxLoad)
                    backToFront_OutToCenter[i, nRow + j] = backToFront_OutToCenter[i, nRow + j] - (backToFront_OutToCenter[i, :].sum() - maxLoad)
        frontToBack_CenterToOut = np.hstack((np.repeat(frontToBack, nTanks + 1, axis=0), fuelMatrix))
        backToFront_CenterToOut = np.hstack((np.repeat(backToFront, nTanks + 1, axis=0), fuelMatrix))
        nTotal = nRow + nTanks - 1
        for i in np.where(frontToBack_CenterToOut.sum(axis=1) > maxLoad)[0]:
            for j in range(nTanks):
                if frontToBack_CenterToOut[i, :].sum() - maxLoad <= 0.0:
                    break
                elif frontToBack_CenterToOut[i, :].sum() - maxLoad > maxFuel[-(j + 1)]:
                    frontToBack_CenterToOut[i, nTotal - j] = 0.0
                    backToFront_CenterToOut[i, nTotal - j] = 0.0
                else:
                    frontToBack_CenterToOut[i, nTotal - j] = frontToBack_CenterToOut[i, nTotal - j] - (frontToBack_CenterToOut[i, :].sum() - maxLoad)
                    backToFront_CenterToOut[i, nTotal - j] = backToFront_CenterToOut[i, nTotal - j] - (backToFront_CenterToOut[i, :].sum() - maxLoad)
        leverMatrix = np.hstack((seatMatrix, tankCoG))
        tow = oEM + mCargo + frontToBack_CenterToOut.sum(axis=1)
        cog_frontToBack_OutToCenter = (MoEM + np.dot(frontToBack_OutToCenter, leverMatrix) + MCargo) / tow
        cog_frontToBack_CenterToOut = (MoEM + np.dot(frontToBack_CenterToOut, leverMatrix) + MCargo) / tow
        cog_backToFront_OutToCenter = (MoEM + np.dot(backToFront_OutToCenter, leverMatrix) + MCargo) / tow
        cog_backToFront_CenterToOut = (MoEM + np.dot(backToFront_CenterToOut, leverMatrix) + MCargo) / tow
        cog_max = np.hstack((cog_backToFront_CenterToOut, cog_backToFront_OutToCenter))
        cog_min = np.hstack((cog_frontToBack_CenterToOut, cog_frontToBack_OutToCenter))
        self.posCoGMIN_fuel_pay0 = cog_min
        self.posCoGMIN_fuel_pay = cog_min
        self.posCoGMAX_fuel_pay0 = cog_max
        self.posCoGMAX_fuel_pay = cog_max
        self.m_TOW_fuel_pay = np.hstack((tow, tow))

    def calc(self):
        """
        Calculates the maximum x location for the overall center of gravity for the aircraft.
        """
        self.createWeightAndBalance()
        maxPosCoG = self.posCoGMAX_fuel_pay0.max()
        lFus = self.parent.fuselage.lfus.getValue()
        if maxPosCoG > lFus:
            self.log.warning('AeroTESS CALC: Max COG position exceeds fuselage, reset to .5 * lFus')
            maxPosCoG = 0.5 * lFus
        return maxPosCoG
