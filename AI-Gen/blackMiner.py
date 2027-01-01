"""Black Miner: runs the rotating drill head.

Drilling (either mouse button): the rotor spins and the pistons creep out and back, over and over.
Not drilling: the pistons pull in and the rotor parks at the nearest 0, 90, 180 or 270 degrees.
The thrusters on the drill head are off except while you press S.

Argument "stop" releases everything and halts the script, "start" resumes. Recompile after changing blocks.
"""
import math

SPIN_RPM = -7.0      # negative is clockwise on this rig
EXTEND_SPEED = 0.3   # m/s, both directions while drilling
RETRACT_SPEED = 0.5  # m/s, pulling in after drilling
END_GAP = 0.1        # metres (about 4 inches) to stop short of fully out and fully closed
PARK_RPM = 5.0       # top speed while parking
REVERSE_FORCE = 885600.0  # newtons, most all drill head thrusters give together on S

run_every(1)
extending = True

cockpit = None
for seat in get_blocks("cockpits"):
    if seat.cube_grid == Me.cube_grid and (cockpit is None or seat.is_main_cockpit):
        cockpit = seat

rotor = None
pistons: list[IMyPistonBase] = []
for motor in get_blocks("rotors"):
    if motor.cube_grid == Me.cube_grid and motor.top_grid is not None:
        arms = [p for p in get_blocks("pistons") if p.cube_grid == motor.top_grid]
        if arms:
            rotor = motor
            pistons = arms

drills = [d for d in get_blocks("drills") if d.is_same_construct_as(Me)]

# thrusters that are off the main grid and push the ship backward
brakes: list[IMyThrust] = []
if cockpit is not None:
    back = cockpit.world_matrix.backward
    brakes = [t for t in get_blocks("thrusters")
              if t.cube_grid != Me.cube_grid and t.is_same_construct_as(Me) and t.world_matrix.backward.dot(back) > 0.9]


def park_rpm(angle):
    # degrees in, rpm out: heads for the nearest quarter turn and slows as it arrives
    error = round(angle / 90) * 90 - angle
    if abs(error) < 0.2:
        return 0.0
    return max(-PARK_RPM, min(PARK_RPM, error * 0.2))


def thrust():
    available = sum(t.max_effective_thrust for t in brakes if t.is_functional)
    if cockpit.move_indicator.z <= 0 or available <= 0:
        return 0.0
    return min(1.0, REVERSE_FORCE / available)


def far_end(piston):
    return piston.max_limit - END_GAP


def near_end(piston):
    return piston.min_limit + END_GAP


def drive(drilling):
    global extending
    # one direction for all pistons, turning only when every one has arrived, so the head stays balanced
    if not drilling:
        extending = True
    elif extending and all(p.current_position >= far_end(p) for p in pistons):
        extending = False
    elif not extending and all(p.current_position <= near_end(p) for p in pistons):
        extending = True
    for piston in pistons:
        out = drilling and extending
        if out:
            piston.velocity = EXTEND_SPEED if piston.current_position < far_end(piston) else 0
        elif piston.current_position > near_end(piston):
            piston.velocity = -(EXTEND_SPEED if drilling else RETRACT_SPEED)
        else:
            piston.velocity = 0
    rotor.rotor_lock = False
    rotor.target_velocity_rpm = SPIN_RPM if drilling else park_rpm(math.degrees(rotor.angle))


def release():
    for t in brakes:
        t.thrust_override_percentage = 0
        t.enabled = True
    for piston in pistons:
        piston.velocity = 0
    if rotor is not None:
        rotor.target_velocity_rpm = 0


def main(argument):
    if argument == "stop":
        release()
        Runtime.update_frequency = UpdateFrequency.none
        print("Stopped. Run with 'start' to resume.")
        return
    if argument == "start":
        Runtime.update_frequency = UpdateFrequency.update1
    if cockpit is None or rotor is None:
        release()
        print("Need a cockpit and a rotor with pistons on it. Fix, then recompile.")
        return
    drilling = any(d.is_activated for d in drills)
    drive(drilling)
    power = thrust()
    for t in brakes:
        t.enabled = power > 0  # switched off otherwise, so nothing but S can fire them
        t.thrust_override_percentage = power
    print("DRILLING" if drilling else "parked")
    print(f"{len(drills)} drills, {len(pistons)} pistons, {len(brakes)} brake thrusters at {power * 100:.0f}%")
