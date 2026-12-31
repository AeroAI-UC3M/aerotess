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

import os
from pylab import *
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
pylonC          = zeroColor["pylon"]
landingGearC    = zeroColor["landingGear"]
payloadC        = zeroColor["payload"]


def plotPayloadRange(plotsDir, payloadRangeData):
    """
    Is used to plot a Paylaod Range Diagramm of the Aircraft configuration
    """
    fig = figure(figsize=(15, 15))
    ax = axes()

    ax.plot([payloadRangeData['designRange']/1000., payloadRangeData['designRange']/1000.],
            [0., payloadRangeData['maxTOM']], 'k-.', label='designPoint')

    ax.plot(payloadRangeData['range'], payloadRangeData['takeoffMass'],
            'o-', color=giveColorForNetworkx(aircraftC), label='actual TakeOff Mass')

    ax.plot(payloadRangeData['range'], payloadRangeData['fuel'],
            'o-', color=giveColorForNetworkx(fuelC), label='mission Fuel Mass')
    
    ax.plot(payloadRangeData['range'], payloadRangeData['landingMass'],
            'o-', color=giveColorForNetworkx(wingC), label='actual Landing Mass')
    
    ax.plot(payloadRangeData['range'], payloadRangeData['payload'],
            'o-', color=giveColorForNetworkx(payloadC), label='carried Payload Mass')

    ax.plot([0., payloadRangeData['maxRange']/1000.], [payloadRangeData['maxZFW']]*2,
            '--', color=giveColorForNetworkx(engineC), label='maximum Zero Fuel Mass')

    ax.plot([0., payloadRangeData['maxRange']/1000.], [payloadRangeData['maxPayload']]*2,
            '--', color=giveColorForNetworkx(payloadC), label='design Payload Mass')
    
    ax.plot([0., payloadRangeData['maxRange']/1000.], [payloadRangeData['maxTOM']]*2,
            '--', color=giveColorForNetworkx(aircraftC), label='maximum TakeOff Mass')

    ax.plot([0., payloadRangeData['maxRange']/1000.], [payloadRangeData['maxLM']]*2,
            '--', color=giveColorForNetworkx(wingC), label='maximum Landing Mass')
    
    ax.plot([0., payloadRangeData['maxRange']/1000.], [payloadRangeData['maxFuel']]*2,
            '--', color=giveColorForNetworkx(fuelC), label='maximum Fuel Mass')
    
    ################################################################################################################
    xlabel('Range [km]')
    ylabel('Mass [kg]')
    grid(False)
    leg = ax.legend(loc='center left',frameon=False)
    for t in leg.get_texts():
        t.set_fontsize('small')      
    title('AeroTESS PayloadRange ',color=(139/255.,0,0))
    prFile = os.path.join(plotsDir, 'payloadRange.pdf')
    fig.savefig(prFile)
    close(fig)
    
    ################################################################################################################
    # Write the points of the payload range diagram to a file
    ################################################################################################################
    points = zip(payloadRangeData['range'], payloadRangeData['payload'])
    PR_outfile = os.path.join(plotsDir, 'PRpoints.csv')
    with open(PR_outfile,'w') as outfile:
        cases = []
        outfile.write('Range0;Payload0;RangeA;PayloadA;RangeB;PayloadB;RangeC;PayloadC\n')
        for p in points:
            cases.append("%f;%f" %(p))
        outfile.write(';'.join(cases) + '\n')

