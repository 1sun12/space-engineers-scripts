#!/usr/bin/env python3
"""Smallest Python -> Space Engineers C# transpiler.

Usage: python3 transpiler/transpile.py transpiler/examples/hello.py
Prints a full .cs file (usings, namespace, Program class) in the same layout as scripts/Hello.cs.
"""
import ast
import json
import sys
from pathlib import Path

# Python type hint -> C# type. Anything not listed (IMyShipDrill, UpdateType...) passes through as is.
TYPES = {"str": "string", "int": "int", "float": "float", "bool": "bool"}

OPS = {
    ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=",
    ast.Is: "==", ast.IsNot: "!=",  # `x is None` -> `x == null`
    ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Mod: "%",
}

USINGS = """using System;
using System.Collections.Generic;
using System.Linq;
using Sandbox.ModAPI.Ingame;
using Sandbox.ModAPI.Interfaces;
using SpaceEngineers.Game.ModAPI.Ingame;
using VRage.Game.GUI.TextPanel;
using VRage.Game.ModAPI.Ingame;
using VRageMath;"""


class Transpiler(ast.NodeVisitor):
    """One visit_<Node> method per Python node type.
    Statements return a list of C# lines. Expressions return one C# string."""

    def generic_visit(self, node):
        # Called for any node type without a visit_ method below: the to-do list, one error at a time.
        raise NotImplementedError(f"line {getattr(node, 'lineno', '?')}: no rule for {type(node).__name__} yet")

    def block(self, statements):
        return ["    " + line for s in statements for line in self.visit(s)]

    def ctype(self, hint):
        """A type hint node -> C# type text."""
        if hint is None or (isinstance(hint, ast.Constant) and hint.value is None):
            return "void"  # no hint, or `-> None`
        if isinstance(hint, ast.Subscript):  # List[IMyShipDrill] -> List<IMyShipDrill>
            return f"{self.ctype(hint.value)}<{self.ctype(hint.slice)}>"
        name = self.visit(hint)
        return TYPES.get(name, name)

    # ---- statements ----

    def visit_FunctionDef(self, node):
        params = ", ".join(f"{self.ctype(a.annotation)} {a.arg}" for a in node.args.args)
        return [f"public {self.ctype(node.returns)} {node.name}({params})", "{", *self.block(node.body), "}"]

    def visit_AnnAssign(self, node):  # drill: IMyShipDrill = drills[0]
        return [f"{self.ctype(node.annotation)} {self.visit(node.target)} = {self.visit(node.value)};"]

    def visit_Assign(self, node):  # drill.Enabled = True
        return [f"{self.visit(node.targets[0])} = {self.visit(node.value)};"]

    def visit_Expr(self, node):  # a call on its own line: Echo("hi")
        return [self.visit(node.value) + ";"]

    def visit_Return(self, node):
        return ["return;" if node.value is None else f"return {self.visit(node.value)};"]

    def visit_If(self, node):
        lines = [f"if ({self.visit(node.test)})", "{", *self.block(node.body), "}"]
        if node.orelse:
            lines += ["else", "{", *self.block(node.orelse), "}"]
        return lines

    # ---- expressions ----

    def visit_Name(self, node):
        return node.id

    def visit_Constant(self, node):
        if isinstance(node.value, bool):  # check bool before int: True is also an int in Python
            return "true" if node.value else "false"
        if node.value is None:
            return "null"
        if isinstance(node.value, str):
            return json.dumps(node.value)  # JSON string escapes are valid C# escapes
        # shortcut: 1.5 comes out as a C# double, so `x: float = 1.5` won't compile; add an f suffix when floats matter
        return repr(node.value)

    def visit_Attribute(self, node):  # drill.Enabled
        return f"{self.visit(node.value)}.{node.attr}"

    def visit_Subscript(self, node):  # drills[0]
        return f"{self.visit(node.value)}[{self.visit(node.slice)}]"

    def visit_Call(self, node):
        args = ", ".join(self.visit(a) for a in node.args)
        if isinstance(node.func, ast.Subscript):  # List[IMyShipDrill]() -> new List<IMyShipDrill>()
            return f"new {self.ctype(node.func)}({args})"
        return f"{self.visit(node.func)}({args})"

    def visit_Compare(self, node):
        # shortcut: one comparison only (a < b), not chains like a < b < c
        return f"{self.visit(node.left)} {OPS[type(node.ops[0])]} {self.visit(node.comparators[0])}"

    def visit_BinOp(self, node):
        return f"({self.visit(node.left)} {OPS[type(node.op)]} {self.visit(node.right)})"

    def visit_Lambda(self, node):  # lambda block: block.IsSameConstructAs(Me)
        params = ", ".join(a.arg for a in node.args.args)
        return f"({params}) => {self.visit(node.body)}"


def transpile(source, name):
    """Python source -> a whole .cs file whose namespace is `name`."""
    body = []
    for statement in ast.parse(source).body:
        body += ["        " + line for line in Transpiler().visit(statement)] + [""]
    return "\n".join([USINGS, "", f"namespace {name}", "{", "    class Program : MyGridProgram", "    {",
                      *body[:-1], "    }", "}", ""])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 transpile.py <script.py>")
    path = Path(sys.argv[1])
    print(transpile(path.read_text(), path.stem[:1].upper() + path.stem[1:]), end="")
