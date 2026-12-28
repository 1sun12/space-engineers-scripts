using System;
using System.Collections.Generic;using System.Linq;
using Sandbox.ModAPI.Ingame;
using Sandbox.ModAPI.Interfaces;
using SpaceEngineers.Game.ModAPI.Ingame;
using VRage.Game.GUI.TextPanel;
using VRage.Game.ModAPI.Ingame;
using VRageMath;
 
namespace turnOnSingleDrill {
        class Program : MyGridProgram {
                public void Main(string argument, UpdateType updateSource) {
                        List<IMyShipDrill> drills = new List<IMyShipDrill>();
                        GridTerminalSystem.GetBlocksOfType<IMyShipDrill>(drills);
                        IMyShipDrill drill = drills[0];
                        drill.Enabled = true;
                }
        }
}
