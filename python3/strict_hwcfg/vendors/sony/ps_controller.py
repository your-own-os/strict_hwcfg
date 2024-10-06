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


class PS3:
    fullName = 'PlayStation 3 controller'

    def __init__(self, joystickNumber = 0):
        self.axisNames = {
            0: 'LEFT-X',
            1: 'LEFT-Y',
            2: 'L2',
            3: 'RIGHT-X',
            4: 'RIGHT-Y',
            5: 'R2'
        }
        self.buttonNames = {
            0:  'CROSS',
            1:  'CIRCLE',
            2:  'TRIANGLE',
            3:  'SQUARE',
            4:  'L1',
            5:  'R1',
            6:  'L2',
            7:  'R2',
            8:  'SELECT',
            9:  'START',
            10: 'PS',
            11: 'L3',
            12: 'R3',
            13: 'DPAD-UP',
            14: 'DPAD-DOWN',
            15: 'DPAD-LEFT',
            16: 'DPAD-RIGHT'
        }
        self._setupReverseMaps()


# PS3 controller settings for older Raspbian versions
#class PS3(Gamepad):
#    fullName = 'PlayStation 3 controller'
#
#    def __init__(self, joystickNumber = 0):
#        Gamepad.__init__(self, joystickNumber)
#        self.axisNames = {
#            0:  'LEFT-X',
#            1:  'LEFT-Y',
#            2:  'RIGHT-X',
#            3:  'RIGHT-Y',
#            4:  'roll-1',
#            5:  'pitch',
#            6:  'roll-2',
#            8:  'DPAD-UP',
#            9:  'DPAD-RIGHT',
#            10: 'DPAD-DOWN',
#            11: 'DPAD-LEFT',
#            12: 'L2',
#            13: 'R2',
#            14: 'L1',
#            15: 'R1',
#            16: 'TRIANGLE',
#            17: 'CIRCLE',
#            18: 'CROSS',
#            19: 'SQUARE'
#        }
#        self.buttonNames = {
#            0:  'SELECT',
#            1:  'L3',
#            2:  'R3',
#            3:  'START',
#            4:  'DPAD-UP',
#            5:  'DPAD-RIGHT',
#            6:  'DPAD-DOWN',
#            7:  'DPAD-LEFT',
#            8:  'L2',
#            9:  'R2',
#            10: 'L1',
#            11: 'R1',
#            12: 'TRIANGLE',
#            13: 'CIRCLE',
#            14: 'CROSS',
#            15: 'SQUARE',
#            16: 'PS'
#        }
#        self._setupReverseMaps()


class PS4:
    fullName = 'PlayStation 4 controller'

    def __init__(self, joystickNumber = 0):
        self.axisNames = {
            0: 'LEFT-X',
            1: 'LEFT-Y',
            2: 'L2',
            3: 'RIGHT-X',
            4: 'RIGHT-Y',
            5: 'R2',
            6: 'DPAD-X',
            7: 'DPAD-Y'
        }
        self.buttonNames = {
            0:  'CROSS',
            1:  'CIRCLE',
            2:  'TRIANGLE',
            3:  'SQUARE',
            4:  'L1',
            5:  'R1',
            6:  'L2',
            7:  'R2',
            8:  'SHARE',
            9:  'OPTIONS',
            10: 'PS',
            11: 'L3',
            12: 'R3'
        }
        self._setupReverseMaps()


# PS4 controller settings for older Raspbian versions
#class PS4(Gamepad):
#    fullName = 'PlayStation 4 controller'
#
#    def __init__(self, joystickNumber = 0):
#        Gamepad.__init__(self, joystickNumber)
#        self.axisNames = {
#            0: 'LEFT-X',
#            1: 'LEFT-Y',
#            2: 'RIGHT-X',
#            3: 'L2',
#            4: 'R2',
#            5: 'RIGHT-Y',
#            6: 'DPAD-X',
#            7: 'DPAD-Y'
#        }
#        self.buttonNames = {
#            0:  'SQUARE',
#            1:  'CROSS',
#            2:  'CIRCLE',
#            3:  'TRIANGLE',
#            4:  'L1',
#            5:  'R1',
#            6:  'L2',
#            7:  'R2',
#            8:  'SHARE',
#            9:  'OPTIONS',
#            10: 'L3',
#            11: 'R3',
#            12: 'PS',
#            13: 'PAD'
#        }
#        self._setupReverseMaps()
