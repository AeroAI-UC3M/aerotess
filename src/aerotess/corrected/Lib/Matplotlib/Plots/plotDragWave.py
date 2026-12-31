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
from pylab import *

from aerotess.corrected.Lib.Matplotlib.matplotlib import createFigure, saveFigure
from aerotess.corrected.Lib.Colors.colors import zeroColor, giveColorForNetworkx




#Get the Colors from central location! Corporate Design ftw!
aircraftC       = zeroColor["aircraft"]
wingC           = zeroColor["wing"]
fuselageC       = zeroColor["fuselage"]
engineC         = zeroColor["engine"]
atmosphereC     = zeroColor["atmosphere"]
vtpC            = zeroColor["vtp"]
htpC            = zeroColor["htp"]
fuelC           = zeroColor["fuel"]
systemsC        = zeroColor["systems"]
airfoilC        = zeroColor["airfoil"]
inletC          = zeroColor["pylon"]
landingGearC    = zeroColor["landingGear"]
payloadC        = zeroColor["payload"]


def plotDragWave(plotsDir, myAircraft):
    # make a square figure and axes
    fig         = figure(figsize=(15,15))
    ax          = axes([0.1, 0.1, 0.8, 0.8])

    labels      = []
    fracs       = []
    colors      = []

    labels.append(myAircraft.wing.id)
    fracs.append(1000*myAircraft.wing.cDw_s.getValue())
    colors.append(giveColorForNetworkx(wingC))


    labels.append(myAircraft.htp.id)
    fracs.append(1000*myAircraft.htp.cDw_s.getValue())
    colors.append(giveColorForNetworkx(htpC))


    labels.append(myAircraft.vtp.id)
    fracs.append(1000*myAircraft.vtp.cDw_s.getValue())
    colors.append(giveColorForNetworkx(vtpC))


    labels.append(myAircraft.fuselage.id)
    fracs.append(1000*myAircraft.fuselage.cDw_s.getValue())
    colors.append(giveColorForNetworkx(fuselageC))


    labels.append('payload')
    fracs.append(1000*myAircraft.payload.dCDPayload_sw.getValue())
    colors.append(giveColorForNetworkx(payloadC))


    explode=[0.05]*len(labels)
    myPie = pie(fracs, explode=explode,labels=labels,colors=colors, autopct='%1.1f%%', shadow=False)

    legends = []
    for i in range(len(fracs)):
        out = '%-10s= %.4f'%(labels[i],fracs[i]/1000.)
        legends.append(out)

    ax.legend(myPie[0],legends,shadow = False)

    saveFigure(plotsDir, 'Component Wave Drag - Supersonic')
    close(fig)