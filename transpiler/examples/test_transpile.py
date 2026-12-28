"""Self-check. Run: python3 transpiler/test_transpile.py"""
from transpile import transpile

out = transpile('def Main(argument: str, updateSource: UpdateType) -> None:\n    Echo("Hi")\n', "Hi")
assert "namespace Hi\n{\n    class Program : MyGridProgram\n    {\n" in out
assert "        public void Main(string argument, UpdateType updateSource)\n        {\n" in out
assert '            Echo("Hi");\n        }\n    }\n}\n' in out

out = transpile("def F() -> None:\n    x: List[int] = List[int]()\n    y = x is None\n    z = True\n", "T")
assert "List<int> x = new List<int>();" in out
assert "y = x == null;" in out and "z = true;" in out

try:
    transpile("def F() -> None:\n    for i in x:\n        pass\n", "T")
    raise AssertionError("expected an error for a for loop")
except NotImplementedError as e:
    assert "no rule for For" in str(e)

print("ok")
