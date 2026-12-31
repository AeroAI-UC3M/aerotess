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


# Get the Colors from central location! Corporate Design ftw!
colorList = [zeroColor["aircraft"], zeroColor["wing"], zeroColor["fuselage"], zeroColor["engine"],
             zeroColor["atmosphere"], zeroColor["vtp"], zeroColor["htp"], zeroColor["fuel"], zeroColor["systems"],
             zeroColor["airfoil"], zeroColor["pylon"], zeroColor["landingGear"], zeroColor["payload"]]


def plotPie(plotsDir, data, plotTitle, unit=None, scale=1.):
    # make a square figure and axes
    fig         = figure(figsize=(15, 15))
    ax          = axes([0.1, 0.1, 0.8, 0.8])
    
    labels      = []
    fracs       = []
    colors      = []
    
    color_idx = 0
    for item_key, value in data.iteritems():
        labels.append(item_key)
        fracs.append(scale * value)
        colors.append(giveColorForNetworkx(colorList[color_idx]))
        color_idx += 1
        color_idx %= len(colorList)

    # ===========================================================================
    # Plot
    # ===========================================================================
    explode = [0.05]*len(labels)
    myPie = pie(fracs, explode=explode, labels=labels, colors=colors, autopct='%1.1f%%', shadow=True)
    
    legends = []
    for i in range(len(fracs)):
        if unit is not None:
            out = '%-10s= %.4f[%s]' % (labels[i], fracs[i] / scale, unit)
        else:
            out = '%-10s= %.4f' % (labels[i], fracs[i] / scale)
        legends.append(out)
    
    ax.legend(myPie[0], legends, shadow=True)

    saveFigure(plotsDir, plotTitle)
    close(fig)
