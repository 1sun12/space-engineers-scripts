using System;
using System.Collections.Generic;
using System.Linq;
using Sandbox.ModAPI.Ingame;
using Sandbox.ModAPI.Interfaces;
using SpaceEngineers.Game.ModAPI.Ingame;
using VRage.Game.GUI.TextPanel;
using VRage.Game.ModAPI.Ingame;
using VRageMath;

namespace Hello
{
    class Program : MyGridProgram
    {
        // cursor here to copy the script (see README)
        public void Main(string argument, UpdateType updateSource)
        {
            Echo("Hello from Neovim");
        }
    }
}
