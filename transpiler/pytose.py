#!/usr/bin/env python3

import ast, sys
from pathlib import Path
from enum import Enum, IntEnum, auto

class CS_TYPES(IntEnum):
    BOOL        = 1
    SBYTE       = auto()    # 2
    BYTE        = auto()    # 3
    SHORT       = auto()    # 4
    USHORT      = auto()    # 5
    INT         = auto()    # 6
    UINT        = auto()    # 7
    LONG        = auto()    # 8
    ULONG       = auto()    # 9
    CHAR        = auto()    # 10
    FLOAT       = auto()    # 11
    DOUBLE      = auto()    # 12
    DECIMAL     = auto()    # 13

class Show(ast.NodeVisitor):
    def visit_Call(self, node):
        print('line: ', node.lineno)
        self.generic_visit(node)
    def visit_Constant(self, node):
        print('line: ', node.lineno)
        self.generic_visit(node)

file_name = sys.argv[1]
cwd = Path.cwd() / file_name
src = cwd.read_text()
parsed_code = ast.parse(src)
print(ast.dump(parsed_code, indent=4))
print('\n\n---\n')
Show().visit(ast.parse(src))








# print('~ starting transpile ~')
#
# file_name = sys.argv[1]
# cwd = Path.cwd() / file_name
# src = cwd.read_text()
#
# parse = ast.parse(src)
# node = parse.body[0]
#
# print('Hello, World!')
# print(ast.dump(parse, indent=4))
#
# a = 'Echo("%s");'
#
# for i in ast.walk(parse):
#     if type(i).__name__ == 'Expr':
#         if type(i.value).__name__ == 'Call':
#             if hasattr(i.value.args[0], 'value'):
#                 print(i.value.args[0].value)
#                 output = Path.cwd() / 'test.cs'
#                 code = a % (i.value.args[0].value)
#                 with open(output, 'a+') as f:
#                     f.write(code + '\n')
#                     print('!!! WROTE TO FILE !!!')

# with open(src, mode) as f:
#     content = f.read()
#     parsedCode = ast.parse(content)
#
#     for node in ast.walk(parsedCode):
#         print(type(node).__name__)
#
#     for node in ast.iter_child_nodes(parsedCode):
#         print(type(node).__name__)
#
# print(ast.dump(parsedCode, indent=4))

