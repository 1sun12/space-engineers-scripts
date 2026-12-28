#!/usr/bin/env python3

import ast, sys
from pathlib import Path

print('~ starting transpile ~')

file_name = sys.argv[1]
cwd = Path.cwd() / file_name
src = cwd.read_text()

parse = ast.parse(src)
node = parse.body[0]

print('Hello, World!')
print(ast.dump(parse, indent=4))

a = 'Echo("%s");'

for i in ast.walk(parse):
    if type(i).__name__ == 'Expr':
        if type(i.value).__name__ == 'Call':
            if hasattr(i.value.args[0], 'value'):
                print(i.value.args[0].value)
                output = Path.cwd() / 'test.cs'
                code = a % (i.value.args[0].value)
                with open(output, 'a+') as f:
                    f.write(code + '\n')
                    print('!!! WROTE TO FILE !!!')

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

