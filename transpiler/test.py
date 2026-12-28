import ast

src = "print('Hello, World!')"

parsedCode = ast.parse(src)

print(ast.dump(parsedCode))
