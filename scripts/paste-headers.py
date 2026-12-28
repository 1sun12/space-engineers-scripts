#!/usr/bin/env python3
import sys

script_name = sys.argv[1]
mode = 'a'
headers = '\n'.join((
'using System;',
'using System.Collections.Generic;'
'using System.Linq;',
'using Sandbox.ModAPI.Ingame;',
'using Sandbox.ModAPI.Interfaces;',
'using SpaceEngineers.Game.ModAPI.Ingame;',
'using VRage.Game.GUI.TextPanel;',
'using VRage.Game.ModAPI.Ingame;',
'using VRageMath;',
' ',
f'namespace {script_name}',
))

with open(script_name, mode) as f:
    f.write(headers)

print(f'~ headers successfully appended to {script_name} ~')
