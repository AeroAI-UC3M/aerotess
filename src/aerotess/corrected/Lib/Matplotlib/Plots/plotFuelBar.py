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

import matplotlib.pyplot as pltBar
import numpy as np
from aerotess.corrected.Lib.Matplotlib.matplotlib import saveFigure


def plotFuelBar(plotsDir, myAircraft):
    width = 0.75
    fig = pltBar.figure(figsize=(15,15))
    ax  = pltBar.axes()

    labels      = []
    fuels       = []
    names       = []
    percents    = []

    mFuel = myAircraft.fuel.mFuelCombat.getValue()

    # Get fuel for each mission segment and percentage of total mission fuel
    for segment in range(len(myAircraft.mission.missionSEQ)):
        fuel = myAircraft.acStatus.acStatus[('segment%s' % segment)]['fuelConsumed']
        fuels.append(fuel)
        names.append(myAircraft.acStatus.acStatus[('segment%s' % segment)]['uID'])
        labels.append(segment)
        percents.append(100. * fuel/mFuel)

    rects = ax.bar(labels, fuels, width, color='r', align='center')
    pltBar.xlim(-width/2., labels[-1]+width/2.)
    pltBar.xticks(np.arange(labels[0], labels[-1]+1, 1.0))

    # Display percentage fuel on top of each column
    height1 = 0
    for ii,rect in enumerate(rects):
        height = rect.get_height()
        if height > height1:
            height1 = height
    for ii,rect in enumerate(rects):
        height = rect.get_height()
        pltBar.text(rect.get_x()+rect.get_width()/2., height+0.02*height1, '%.2f%%'% (percents[ii]),
                ha='center', va='bottom', rotation=90)

    # Set labels of bars to their corresponding mission segment
    xticks_pos = [0.65*patch.get_width() + patch.get_xy()[0] for patch in rects]
    pltBar.xticks(xticks_pos, names,  ha='right', rotation=45)
    pltBar.xlabel('Mission segment', fontsize=18)
    pltBar.ylabel('Fuel consumption [kg]', fontsize=18)

    # Set annotation
    fuelText = ('Mission fuel = %.2f[kg]' % mFuel)
    pltBar.annotate(fuelText, xy=(1, 1), xytext=(-12, -12), ha='right', va='top',
                    xycoords='axes fraction', textcoords='offset points', fontsize=22)

    saveFigure(plotsDir, 'Mission Fuel')
    pltBar.close(fig)