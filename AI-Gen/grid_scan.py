"""Grid Scan: dumps every terminal block on this ship and its subgrids (not docked ships), for pasting into an AI.

Press Run, wait for "Done", then open this block's Custom Data, select all, copy.
Big grids are split into pages: run again with 2, 3, ... as the argument.
"""

PAGE_LIMIT = 60000  # shortcut: assumed safe size for Custom Data, lower it if pages arrive cut off
BUDGET = 15000      # instructions per tick, the game allows 50000
HIDDEN = ["ShowInTerminal", "ShowInInventory", "ShowInToolbarConfig", "Name", "CustomData"]

job = None
pages: list[str] = []
grids: list[IMyCubeGrid] = []  # 0 is the programmable block's grid, then subgrids


def direction(world):
    # a world direction in the main grid's axes: a name if square to them, numbers if a rotor or hinge has tilted it
    m = Me.cube_grid.world_matrix
    x = world.dot(m.right)
    y = world.dot(m.up)
    z = world.dot(m.backward)
    if abs(x) > 0.99:
        return "Right" if x > 0 else "Left"
    if abs(y) > 0.99:
        return "Up" if y > 0 else "Down"
    if abs(z) > 0.99:
        return "Backward" if z > 0 else "Forward"
    return f"({x:.2f},{y:.2f},{z:.2f})"


def position(block):
    if block.cube_grid == Me.cube_grid:
        return f"{block.position.x},{block.position.y},{block.position.z}"
    main = Me.cube_grid
    offset = block.get_position() - main.grid_integer_to_world(Vector3I(0, 0, 0))
    m = main.world_matrix
    size = main.grid_size
    return f"{offset.dot(m.right) / size:.1f},{offset.dot(m.up) / size:.1f},{offset.dot(m.backward) / size:.1f}"


def grid_label(grid):
    return f"subgrid #{grids.index(grid)}" if grid in grids else "a subgrid with no terminal blocks"


def clean(text, limit):
    text = text.replace("\r", "").strip().replace("\n", " / ")
    if len(text) > limit:
        return text[:limit] + "...(cut)"
    return text


def vec(v):
    return f"{v.x:.1f},{v.y:.1f},{v.z:.1f}"


def value_of(block, prop):
    kind = prop.type_name
    if kind == "Boolean":
        return str(block.get_value[bool](prop.id))
    if kind == "Single":
        return f"{round(block.get_value[float](prop.id), 3)}"
    if kind == "Int64":
        return str(block.get_value[long](prop.id))
    if kind == "Color":
        c = block.get_value[Color](prop.id)
        return f"rgb({c.r},{c.g},{c.b})"
    if kind == "StringBuilder":
        return clean(block.get_value[StringBuilder](prop.id).to_string(), 200)
    return f"({kind})"


def property_line(block):
    props: list[ITerminalProperty] = []
    block.get_properties(props)
    parts: list[str] = []
    for prop in props:
        if prop.id not in HIDDEN:
            try:
                parts.append(f"{prop.id}={value_of(block, prop)}")
            except Exception:
                parts.append(f"{prop.id}=?")
    return "; ".join(parts)


def extras(block):
    out_list: list[str] = []
    if isinstance(block, Thruster):
        out_list.append(f"pushes ship toward {direction(block.world_matrix.backward)}; max effective thrust {block.max_effective_thrust:.0f} N")
    if isinstance(block, Piston):
        out_list.append(f"position {block.current_position:.2f} m; status {block.status}")
    if isinstance(block, Rotor):
        out_list.append(f"angle {block.angle * 57.29578:.1f} deg")
    if isinstance(block, IMyMechanicalConnectionBlock):
        top = block.top_grid
        if top is not None:
            out_list.append("carries " + grid_label(top))
    if isinstance(block, Connector):
        out_list.append(f"connector {block.status}")
    if isinstance(block, Door):
        out_list.append(f"door {block.status}")
    if isinstance(block, LandingGear):
        out_list.append(f"lock {block.lock_mode}")
    if isinstance(block, Battery):
        out_list.append(f"stored {block.current_stored_power:.2f}/{block.max_stored_power:.2f} MWh; {block.charge_mode}")
    if isinstance(block, Tank):
        out_list.append(f"filled {block.filled_ratio * 100:.1f}%")
    return "; ".join(out_list)


def inventory_line(block, index):
    inv = block.get_inventory(index)
    items: list[MyInventoryItem] = []
    inv.get_items(items)
    parts: list[str] = []
    for item in items:
        kind = item.type.type_id.replace("MyObjectBuilder_", "")
        parts.append(f"{kind}/{item.type.subtype_id} x{round(float(item.amount), 2)}")
    listed = ", ".join(parts) if parts else "empty"
    return f"inventory {index} ({inv.volume_fill_factor * 100:.0f}% full): {listed}"


def type_of(block):
    kind = block.block_definition.type_id_string.replace("MyObjectBuilder_", "")
    return f"{kind}/{block.block_definition.subtype_name}"


def describe(block):
    state = ""
    if isinstance(block, IMyFunctionalBlock):
        state = " | ON" if block.enabled else " | OFF"
    if not block.is_functional:
        state += " | DAMAGED/UNFINISHED"
    elif not block.is_working:
        state += " | NOT WORKING"
    if block.cube_grid != Me.cube_grid:
        state += " | on " + grid_label(block.cube_grid)
    lines: list[str] = []
    lines.append(f"- \"{block.custom_name}\" | pos {position(block)} | fwd {direction(block.world_matrix.forward)} up {direction(block.world_matrix.up)}{state}")
    extra = extras(block)
    if extra:
        lines.append("  state: " + extra)
    info = clean(block.detailed_info, 600)
    if info:
        lines.append("  info: " + info)
    props = property_line(block)
    if props:
        lines.append("  props: " + props)
    for i in range(block.inventory_count):
        lines.append("  " + inventory_line(block, i))
    if block != Me and block.custom_data:
        lines.append("  custom data: " + clean(block.custom_data, 1000))
    return "\n".join(lines)


def header(blocks):
    grid = Me.cube_grid
    size = "large" if grid.grid_size > 1 else "small"
    kind = "station" if grid.is_static else "ship"
    lines: list[str] = []
    lines.append(f"# Grid scan: {grid.custom_name}")
    lines.append(f"{size} grid {kind}, {len(blocks)} terminal blocks, main grid bounds {grid.min} to {grid.max} (block units of {grid.grid_size} m)")
    lines.append("This grid and its subgrids, no docked ships. Armor and other non-terminal blocks are invisible to scripts.")
    lines.append("All pos and directions are in the main grid's coordinates: +X Right, +Y Up, +Z Backward. Subgrid values are a snapshot, they change as parts move.")
    for i in range(1, len(grids)):
        cell = "large" if grids[i].grid_size > 1 else "small"
        lines.append(f"subgrid #{i}: \"{grids[i].custom_name}\" ({cell} grid)")
    lines.append(f"This script runs on \"{Me.custom_name}\".")
    controllers = [b for b in blocks if isinstance(b, IMyShipController)]
    if controllers:
        seat = controllers[0]
        for c in controllers:
            if c.is_main_cockpit:
                seat = c
        lines.append(f"Reference controller \"{seat.custom_name}\": fwd {direction(seat.world_matrix.forward)} up {direction(seat.world_matrix.up)}")
        mass = seat.calculate_ship_mass()
        gravity = seat.get_natural_gravity()
        lines.append(f"mass {mass.physical_mass:.0f} kg (empty {mass.base_mass} kg); speed {seat.get_ship_speed():.1f} m/s; natural gravity {gravity.length() / 9.81:.2f} g")
        lines.append(f"world position {vec(seat.get_position())}")
    return "\n".join(lines)


def group_lines():
    groups: list[IMyBlockGroup] = []
    GridTerminalSystem.get_block_groups(groups)
    lines: list[str] = ["## Block groups"]
    for group in groups:
        members: list[IMyTerminalBlock] = []
        group.get_blocks(members)
        names = [f"\"{b.custom_name}\"" for b in members if b.is_same_construct_as(Me)]
        if names:
            lines.append(f"- \"{group.name}\": " + ", ".join(names))
    return "\n".join(lines)


def action_line(block):
    actions: list[ITerminalAction] = []
    block.get_actions(actions)
    ids = [a.id for a in actions]
    return "actions: " + ", ".join(ids)


def paginate(chunks):
    pages.clear()
    page = ""
    for chunk in chunks:
        if page and len(page) + len(chunk) > PAGE_LIMIT:
            pages.append(page)
            page = ""
        page += chunk + "\n"
    pages.append(page)


def show(number):
    if number < 1 or number > len(pages):
        print(f"No page {number}. Pages: {len(pages)}")
        return
    Me.custom_data = f"[page {number} of {len(pages)}]\n" + pages[number - 1]
    print(f"Done. Page {number} of {len(pages)} is in this block's Custom Data.")
    if len(pages) > 1:
        print("Run with a page number as the argument to see the others.")


def scan():
    found: list[IMyTerminalBlock] = []
    GridTerminalSystem.get_blocks_of_type[IMyTerminalBlock](found)
    blocks = [b for b in found if b.is_same_construct_as(Me)]
    grids.clear()
    grids.append(Me.cube_grid)
    for b in blocks:
        if b.cube_grid not in grids:
            grids.append(b.cube_grid)
    keys = [type_of(b) for b in blocks]
    kinds: list[str] = []
    for key in keys:
        if key not in kinds:
            kinds.append(key)
    kinds.sort()
    chunks: list[str] = [header(blocks), group_lines()]
    yield True
    done = 0
    for kind in kinds:
        first = True
        for i in range(len(blocks)):
            if keys[i] != kind:
                continue
            if Runtime.current_instruction_count > BUDGET:
                print(f"Scanning {done}/{len(blocks)}")
                yield True
            if first:
                count = len([k for k in keys if k == kind])
                chunks.append(f"## {kind} x{count}\n" + action_line(blocks[i]))
                first = False
            chunks.append(describe(blocks[i]))
            done += 1
    paginate(chunks)
    show(1)


def main(argument):
    global job
    if job is None:
        if argument.isdigit() and pages:
            show(int(argument))
            return
        job = scan()
        Runtime.update_frequency = UpdateFrequency.update1
    if not next(job, False):
        job = None
        Runtime.update_frequency = UpdateFrequency.none
