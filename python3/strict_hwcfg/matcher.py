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


from .util import Expression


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


class MatchMachine:

    def __init__(self):
        self._exprDict = {
            "component": dict(),
            "device": dict(),
            "connector": dict(),
        }

    def add_expression(self, category, expression, func):
        assert expression not in self._exprDict
        self._exprDict[category][expression] = func

    def evaluate(self, machine):
        self._machine = machine
        self._componentIndex = None
        self._index = None

        # components
        for expr, func in self._exprDict["component"].items():
            exprObj = Expression(expr)
            self._index = 0
            while self._index < self._machine._components:
                vars = [
                    ("component", self._machine._components[self._index]),
                ]
                if exprObj.evaluate(vars):
                    func(self._machine._components[self._index])
                self._index += 1

        # devices
        for expr, func in self._exprDict["device"].items():
            exprObj = Expression(expr)

            if len(self._machine._components) > 0:
                self._componentIndex = 0                # iterating component.device
            else:
                self._componentIndex = None             # iterating machine.device
            self._index = -1

            while self._index is not None:
                if self._componentIndex is not None:
                    vars = [
                        ("component", self._machine._components[self._componentIndex]),
                        ("device", self._machine._components[self._componentIndex]._getDevices()[self._index])
                    ]
                else:
                    vars = [
                        ("component", None),
                        ("device", self._machine._devices[self._index])
                    ]
                if exprObj.evaluate(vars):
                    if self._componentIndex is not None:
                        func(self._machine._components[self._componentIndex]._getDevices()[self._index])
                    else:
                        func(self._machine._devices[self._index])
                self._nextDevice()

        # connectors
        for expr, func in self._exprDict["connectors"].items():
            exprObj = Expression(expr)

            if len(self._machine._components) > 0:
                self._componentIndex = 0                # iterating component.connector
            else:
                self._componentIndex = None             # iterating machine.connector
            self._index = -1

            while self._index is not None:
                if self._componentIndex is not None:
                    vars = [
                        ("component", self._machine._components[self._componentIndex]),
                        ("connector", self._machine._components[self._componentIndex]._getConnectors()[self._index])
                    ]
                else:
                    vars = [
                        ("component", None),
                        ("connector", self._machine._connectors[self._index])
                    ]
                if exprObj.evaluate(vars):
                    if self._componentIndex is not None:
                        func(self._machine._components[self._componentIndex]._getConnectors()[self._index])
                    else:
                        func(self._machine._connectors[self._index])
                self._next()

        del self._componentIndex
        del self._index
        del self._machine

    def _nextDevice(self):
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

    def _nextConnector(self):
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


class MatchComponent:

    def __init__(self):
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self, component):
        bOk = False
        for expr, func in self._exprDict.items():
            if Expression(expr).evaluate([("component", component)]):
                assert not bOk
                func(self._component)
                bOk = True


class MatchDevice:

    def __init__(self):
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self, device):
        bOk = False
        for expr, func in self._exprDict.items():
            if Expression(expr).evaluate([("device", device)]):
                assert not bOk
                func(device)
                bOk = True


class MatchConnector:

    def __init__(self):
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self, connector):
        bOk = False
        for expr, func in self._exprDict.items():
            if Expression(expr).evaluate([("connector", connector)]):
                assert not bOk
                func(self._connector)
                bOk = True
