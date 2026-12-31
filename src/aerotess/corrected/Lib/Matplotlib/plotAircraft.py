#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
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
'''
# Modified by the AeroTESS project (UC3M): Python 3 and corrections, see src/aerotess/corrected/MODIFICATIONS.md


from aerotess.corrected.Lib.Matplotlib.Plots.plotConvergence import plotConvergence
from aerotess.corrected.Lib.Matplotlib.Plots.plotGeometry import plotGeometry
from aerotess.corrected.Lib.Matplotlib.Plots.plotPayloadRange import plotPayloadRange
from aerotess.corrected.Lib.Matplotlib.Plots.plotPie import plotPie


def plotAircraft(plotsDir, myAircraft, mTOMData, mFuelData, oEMData, dragData, docData, cocData, payloadRangeData):
    '''
    calls other plotting subroutines
    '''
    myAircraft.log.info('')
    myAircraft.log.info("##############################################################################")
    myAircraft.log.info("AeroTESS Plotting")
    myAircraft.log.info("creating visualization in ReturnDirectory")
    myAircraft.log.info("##############################################################################")
    
    
    plotGeometry(plotsDir, myAircraft)
    myAircraft.log.debug("AeroTESS PLOT: Geometry done.")

    try:
        plotPie(plotsDir, mTOMData, 'MTOM Breakdown', unit='kg')
        myAircraft.log.debug("AeroTESS PLOT: MTOM cake done.")
    except ValueError:
        myAircraft.log.debug("AeroTESS PLOT: MTOM cake could not be plotted. Please check if the values are feasible.")

    try:
        plotPie(plotsDir, mFuelData, 'mFUEL Breakdown', unit='kg')
        myAircraft.log.debug("AeroTESS PLOT: MFUEL cake done.")
    except ValueError:
        myAircraft.log.debug("AeroTESS PLOT: MFUEL cake could not be plotted. Please check if the values are feasible.")

    try:
        plotPie(plotsDir, oEMData, 'OEM Breakdown', unit='kg')
        myAircraft.log.debug("AeroTESS PLOT: OEM cake done.")
    except ValueError:
        myAircraft.log.debug("AeroTESS PLOT: OEM cake could not be plotted. Please check if the values are feasible.")

    #plotConvergence(plotsDir, myAircraft)
    #myAircraft.log.debug("AeroTESS PLOT: Convergence history done.")

    try:
        plotPie(plotsDir, dragData, 'Component Drag', scale=1000.)
        myAircraft.log.debug("AeroTESS PLOT: Component drag cake done.")
    except ValueError:
        myAircraft.log.debug("AeroTESS PLOT: Component drag cake could not be plotted. Please check if the values are feasible.")

    if docData != {}:
        try:
            plotPie(plotsDir, docData, 'DOC Breakdown', unit='EU/bh')
            myAircraft.log.debug("AeroTESS PLOT: DOC cake done.")
        except ValueError:
            myAircraft.log.debug("AeroTESS PLOT: DOC cake could not be plotted. Please check if the values are feasible.")

    if cocData != {}:
        try:
            plotPie(plotsDir, cocData, 'COC Breakdown', unit='EU/bh')
            myAircraft.log.debug("AeroTESS PLOT: COC cake done.")
        except ValueError:
            myAircraft.log.debug("AeroTESS PLOT: COC cake could not be plotted. Please check if the values are feasible.")

    plotPayloadRange(plotsDir, payloadRangeData)
    myAircraft.log.info("AeroTESS PLOT: Payloadrange done.")
    
    myAircraft.log.info("AeroTESS PLOT: done.")
