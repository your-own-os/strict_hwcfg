#!/usr/bin/python3

# Copyright (c) 2020-2021 Fpemud <fpemud@sina.com>
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.



class Match:

    def __init__(self):
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func


class MatchComponent(Match):

    def evaluate(self, component):
        bOk = False
        for expr, func in self._exprDict.items():
            if Expression(expr).evaluate([("component", component)]):
                assert not bOk
                func(self._component)
                bOk = True


class MatchDevice(Match):

    def evaluate(self, device):
        bOk = False
        for expr, func in self._exprDict.items():
            if Expression(expr).evaluate([("device", device)]):
                assert not bOk
                func(device)
                bOk = True


class MatchConnector(Match):

    def evaluate(self, connector):
        bOk = False
        for expr, func in self._exprDict.items():
            if Expression(expr).evaluate([("connector", connector)]):
                assert not bOk
                func(self._connector)
                bOk = True


class MatchDevices(Match):

    def evaluate(self, devices):
        for device in devices:
            bOk = False
            for expr, func in self._exprDict.items():
                if Expression(expr).evaluate([("device", device)]):
                    assert not bOk
                    func(device)
                    bOk = True


class MatchConnectors(Match):

    def evaluate(self, connectors):
        for connector in connectors:
            bOk = False
            for expr, func in self._exprDict.items():
                if Expression(expr).evaluate([("connector", connector)]):
                    assert not bOk
                    func(self._connector)
                    bOk = True


class MatchComponentInMachine(Match):

    def evaluate(self, machine):
        self._machine = machine
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            self._resetVariables()
            while not self._eof():
                if exprObj.evaluate(self._getVariables()):
                    func(self._machine._components[self._index])
                self._next()
        del self._machine

    def _getVariables(self):
        return [
            ("component", self._machine._components[self._index]),
        ]

    def _resetVariables(self):
        self._index = -1
        self._next()

    def _next(self):
        self._index += 1

    def _eof(self):
        return self._index >= self._machine._components


class MatchDeviceInMachine(Match):

    def evaluate(self, machine):
        self._machine = machine
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            self._resetVariables()
            while not self._eof():
                if exprObj.evaluate(self._getVariables()):
                    if self._componentIndex is not None:
                        func(self._machine._components[self._componentIndex]._getDevices()[self._index])
                    else:
                        func(self._machine._devices[self._index])
                self._next()
        del self._machine

    def _getVariables(self):
        if self._componentIndex is not None:
            return [
                ("component", self._machine._components[self._componentIndex]),
                ("device", self._machine._components[self._componentIndex]._getDevices()[self._index])
            ]
        else:
            return [
                ("component", None),
                ("device", self._machine._devices[self._index])
            ]

    def _resetVariables(self):
        if len(self._machine._components) > 0:
            self._componentIndex = 0                # iterating component.device
        else:
            self._componentIndex = None             # iterating machine.device
        self._index = -1

    def _next(self):
        while True:
            if self._componentIndex is not None:
                if self._index < len(self._machine._components[self._componentIndex]._getDevices()) - 1:
                    self._index += 1
                    break
                else:
                    if self._componentIndex < len(self._machine._components) - 1:
                        self._componentIndex += 1
                        self._index = -1
                        continue
                    else:
                        self._componentIndex = None
                        self._index = -1
                        continue
            else:
                if self._index < len(self._machine._devices) - 1:
                    self._index += 1
                    break
                else:
                    self._index = None
                    break

    def _eof(self):
        return self._index is None


class MatchConnectorInMachine(Match):

    def evaluate(self, machine):
        self._machine = machine
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            self._resetVariables()
            while not self._eof():
                if exprObj.evaluate(self._getVariables()):
                    if self._componentIndex is not None:
                        func(self._machine._components[self._componentIndex]._getConnectors()[self._index])
                    else:
                        func(self._machine._connectors[self._index])
                self._next()
        del self._machine

    def _getVariables(self):
        if self._componentIndex is not None:
            return [
                ("component", self._machine._components[self._componentIndex]),
                ("connector", self._machine._components[self._componentIndex]._getConnectors()[self._index])
            ]
        else:
            return [
                ("component", None),
                ("connector", self._machine._connectors[self._index])
            ]

    def _resetVariables(self):
        if len(self._machine._components) > 0:
            self._componentIndex = 0                # iterating component.connector
        else:
            self._componentIndex = None             # iterating machine.connector
        self._index = -1

    def _next(self):
        while True:
            if self._componentIndex is not None:
                if self._index < len(self._machine._components[self._componentIndex]._getDevices()) - 1:
                    self._index += 1
                    break
                else:
                    if self._componentIndex < len(self._machine._components) - 1:
                        self._componentIndex += 1
                        self._index = -1
                        continue
                    else:
                        self._componentIndex = None
                        self._index = -1
                        continue
            else:
                if self._index < len(self._machine._connectors) - 1:
                    self._index += 1
                    break
                else:
                    self._index = None
                    break

    def _eof(self):
        return self._index is None
