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


import subprocess


class Util:

    @staticmethod
    def filenameRemoveExt(filename):
        # FIXME
        return filename.replace(".json", "")

    _dmiDecodeCache = dict()

    @classmethod
    def dmiDecodeWithCache(cls, key):
        if key in cls._dmiDecodeCache:
            return cls._dmiDecodeCache[key]

        ret = subprocess.check_output(["dmidecode", "-s", key], universal_newlines=True)
        cls._dmiDecodeCache[key] = ret
        return ret

    @staticmethod
    def udevRuleGetMatchPart(udevRule):
        # FIXME
        assert False
        return None


class Expression:

    class Variable:

        @abc.abstractmethod
        def 


    class VariableVisitor(ast.NodeVisitor):
        def __init__(self, values):
            self.values = values
            
        def visit_Name(self, node):
            if isinstance(node.ctx, ast.Load):
                if node.id in self.values:
                    return self.values[node.id]
            return node


    def __init__(self, expression):
        self._expr = expression

    def evaluate(self):
        try:
            parsed_expr = ast.parse(self._expr, mode='eval')
            visitor = VariableVisitor(values)
            evaluated_expr = visitor.visit(parsed_expr.body)
            result = eval(compile(evaluated_expr, '', 'eval'))
            return result
        except SyntaxError:
            # 表达式解析有错误
            return None




import ast

class VariableVisitor(ast.NodeVisitor):
    def __init__(self, values):
        self.values = values
        
    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load):
            if node.id in self.values:
                return self.values[node.id]
        return node

def evaluate_expression(expression, values):
    try:
        parsed_expr = ast.parse(expression, mode='eval')
        visitor = VariableVisitor(values)
        evaluated_expr = visitor.visit(parsed_expr.body)
        result = eval(compile(evaluated_expr, '', 'eval'))
        return result
    except SyntaxError:
        # 表达式解析有错误
        return None

# 测试
values = {'a': 2, 'b': 3}
expression = "$a == $b"
result = evaluate_expression(expression, values)
print(result)


上述代码中，我们首先定义了一个名为VariableVisitor的自定义解析器访问器，它继承自ast.NodeVisitor。
在VariableVisitor中，我们重写了visit_Name方法，当解析到一个变量名时，如果变量名在values中存在，则返回对应的值，否则保持原样。

接下来，我们定义了一个evaluate_expression函数，它接受一个表达式和一个存储变量值的字典作为参数。
在函数中，我们首先使用ast.parse方法解析表达式成为一个AST对象，然后使用VariableVisitor访问器对AST对象进行访问和修改，将变量替换成对应的值。
最后，我们使用compile函数将修改后的AST对象编译成可执行的代码，并使用eval函数执行该代码，得到最终的结果。

最后，我们定义了一个字典values来存储变量值，然后定义了一个表达式"$a == $b"，并将它们作为参数传入evaluate_expression函数中。
函数返回的结果就是计算得到的结果，这里是False。


如果要写作python表达式格式之外的表达式，参考：https://github.com/axiacore/py-expression-eval
