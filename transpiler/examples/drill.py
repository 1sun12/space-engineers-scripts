def Main(argument: str, updateSource: UpdateType) -> None:
    drills: List[IMyShipDrill] = List[IMyShipDrill]()
    GridTerminalSystem.GetBlocksOfType(drills, lambda block: block.IsSameConstructAs(Me))
    if drills.Count == 0:
        Echo("No drill on this ship.")
        return
    drill: IMyShipDrill = drills[0]
    drill.Enabled = True
    Echo("Drill on: " + drill.CustomName)
