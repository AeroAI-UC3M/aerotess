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
from itertools import product, cycle, chain

from aerotess.corrected.Lib.Matplotlib.matplotlib import createFigure, saveFigure


def plotConDiagram(plotsDir, myAircraft):
    # make a square figure and axes
    fig         = figure(figsize=(15,15))
    # ax          = axes([0.0, 500.0, 0.0, 3.0])
    ax          = ax = fig.add_subplot(111)

    labels      = []
    fracs       = []
    colors      = []

    aref = myAircraft.wing.refArea.getValue()

    wsMETRIC = myAircraft.twTO.ws*4.8824
    wsLMETRIC = np.array(myAircraft.twTO.wsL)*4.8824

    lines = ["-","--","-."]
    colors = ["b","r","g","c"]
    lines = map(''.join, chain(product(lines, colors), product(lines, colors)))
    linecycler = cycle(lines)
    for count in range(len(myAircraft.twTO.missionSEQ)-2):
            ax.plot(wsMETRIC, getattr(myAircraft.twTO, 'tw%s' % count), next(linecycler), label=myAircraft.twTO.missionSEQ[count].capitalize())

    ax.plot(wsLMETRIC,myAircraft.twTO.twL, "k-", label='Landing')
    ax.plot(wsMETRIC,myAircraft.twTO.twMMAX, "k--", label='Max. Mach')
    ax.plot(myAircraft.twTO.wsDES*4.8824, myAircraft.twTO.twDES, 'rs', label='Design point')

    axis([0, myAircraft.twTO.wsL[0]*4.8824*1.5, 0, 3])
    ax.set_xlabel('Wing loading, W/S [kg/m2]', fontsize=20)
    ax.set_ylabel('Thrust to weight ratio, T/W', fontsize=20)
    ax.tick_params(axis='both', which='major', labelsize=18)
    handles, labels = ax.get_legend_handles_labels()
    lgd = ax.legend(handles, labels, numpoints=1, fontsize=18, loc='center left', bbox_to_anchor=(1.0, 0.5))

    save_file_path = plotsDir + '/Constraint Diagram'
    savefig(save_file_path, bbox_extra_artists=(lgd,), bbox_inches='tight')
    close(fig)
import aerotess.corrected._software as _software
