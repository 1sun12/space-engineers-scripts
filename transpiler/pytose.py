#!/usr/bin/env python3

import ast, sys

print('~ starting transpile ~')

src = sys.argv[1]
mode = 'r'
content = ''
parsedCode = ''

with open(src, mode) as f:
    content = f.read()
    parsedCode = ast.parse(content)

    for node in ast.walk(parsedCode):
        print(type(node).__name__)

    for node in ast.iter_child_nodes(parsedCode):
        print(type(node).__name__)

print(ast.dump(parsedCode, indent=4))
