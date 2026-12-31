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


class savedParameter(object):
    def __init__(self, unique_name=None, value=None, used_parameters=None):
        self._value = value
        self.used_parameters = used_parameters

    def get_value(self):
        return self._value

    def get_used_parameters(self):
        return self._used_parameters


class parameterHistory(object):
    def __init__(self):
        self._steps = []

    def add_parameter_set(self, pset):
        '''
        Add a complete list of parameters
        :return:
        '''
        self._steps.append(pset)

    def check_deltas(self, epsilon=1e-6):
        '''
        Checks if which parameters are not converged yet.
        :return:
        '''
        assert (len(self._steps) >= 2)
        deltas = {}
        for key in self._steps[-1].keys():
            delta = self._steps[-1][key].getValue() - self._steps[-2][key].getValue()
            converged = abs(delta) > epsilon
            deltas[key] = [converged, delta]
        return deltas

    def get_not_converged_keys(self, deltas):
        not_converged_keys = []
        for key, value in deltas:
            if not value[0]:
                not_converged_keys.append(key)
        return not_converged_keys

    def get_converged_keys(self, deltas):
        converged_keys = []
        for key, value in deltas:
            if value[0]:
                converged_keys.append(key)
        return converged_keys
