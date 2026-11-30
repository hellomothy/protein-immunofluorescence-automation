#!/usr/bin/env python3

"""Two tray motions: --function 1 circular rocking; --function 2 home then tilt A.



Angles are output/tray degrees. Speed is maximum output degrees/second per axis.

Preview is hardware-free; --execute moves hardware; --simulate uses a fake rig.

"""

from __future__ import annotations

import argparse

from contextlib import contextmanager

import json

import math

from pathlib import Path

import signal

import sys

import time



# BCM GPIO order IN1, IN2, IN3, IN4, matching the user's tested 28BYJ wiring.

PINS = {'roll': (17, 18, 27, 22), 'pitch': (5, 6, 13, 19)}

PITCH_CHANNEL = 7  # Motor B on stationary base; reads moving-frame pitch.

ROLL_CHANNEL = 4  # Motor A on moving frame; both sensors now active.

SEQ = ((1,0,0,0),(1,1,0,0),(0,1,0,0),(0,1,1,0),

       (0,0,1,0),(0,0,1,1),(0,0,0,1),(1,0,0,1))

LIMIT = 15.0

DT = .002

READ_PERIOD = .020

# No fixed acceleration ceiling. Motion still uses eased target trajectories.
# Actual achievable pulse rate and torque depend on the motor/driver/GPIO.
REVERSE_MIN_COMMANDED = 1.0  # Commanded output degrees before checking sign.
REVERSE_MIN_MEASURED = 0.5   # Sustained opposite encoder motion (degrees).
REVERSE_CONFIRM_READS = 3    # Reject single noisy encoder samples.

TOLERANCE = .30

KP = 8.0



class Fault(RuntimeError):

    pass



def wrap(angle):

    return (angle + 180.0) % 360.0 - 180.0



def bounded(value, name, lo, hi):

    if not isinstance(value, (int, float)) or not math.isfinite(value) or not lo <= value <= hi:

        raise ValueError(f'{name} must be a finite number between {lo:g} and {hi:g}')

    return value



def ease(u):

    return 10*u**3 - 15*u**4 + 6*u**5



def ease_derivative(u):

    return 30*u*u*(1-u)*(1-u)



def move_duration(distance, speed):

    # Ease the trajectory without imposing a fixed acceleration limit.

    return max(.5, 1.875*distance/(.75*speed))



def orbit_parameters(angle, speed, cycles):

    omega = .75*speed/angle

    # Smooth phase-speed ramp. No fixed acceleration ceiling; the ramp is
    # shortened for very fast requested motions rather than rejecting them.
    full_phase_time = math.tau*cycles/omega
    ramp = min(.75, full_phase_time/2)
    flat = full_phase_time - ramp

    if flat < 0:

        raise ValueError('Invalid orbital ramp duration')

    return omega, ramp, flat



def orbit_reference(t, angle, omega, ramp, flat):

    """Continuous phase and cosine speed ramps; one full circuit per requested cycle."""

    if t < ramp:

        phase = omega*(t/2-ramp*math.sin(math.pi*t/ramp)/(2*math.pi))

        w = omega*(1-math.cos(math.pi*t/ramp))/2

    elif t < ramp+flat:

        phase = omega*(ramp/2+t-ramp)

        w = omega

    else:

        u = min(ramp, t-ramp-flat)

        phase = omega*(ramp/2+flat+u/2+ramp*math.sin(math.pi*u/ramp)/(2*math.pi))

        w = omega*(1+math.cos(math.pi*u/ramp))/2

    pos = {'roll': angle*math.cos(phase), 'pitch': -angle*math.sin(phase)}

    vel = {'roll': -angle*math.sin(phase)*w, 'pitch': -angle*math.cos(phase)*w}

    return pos, vel



class Sensors:

    """Only mux selection is written. No AS5600 configuration/EEPROM/burn writes."""

    def __init__(self, bus_factory=None):

        if bus_factory is None:

            from smbus2 import SMBus

            bus_factory = SMBus

        self.bus = bus_factory(1)

        try:

            self.saved_mask = self.bus.read_byte(0x70)

        except BaseException:

            self.bus.close()

            raise

    def raw(self, channel):

        self.bus.write_byte(0x70, 1 << channel)  # Replace mask, never OR two sensors together.

        status = self.bus.read_byte_data(0x36, 0x0B)

        if not status & 0x20 or status & 0x18:

            raise Fault(f'AS5600 channel {channel}: unhealthy magnet, STATUS=0x{status:02x}; '

                        'require MD=1, ML=0, MH=0. Check the magnet/gap.')

        data = self.bus.read_i2c_block_data(0x36, 0x0C, 2)

        if len(data) != 2 or any(not isinstance(v, int) or not 0 <= v <= 255 for v in data):

            raise Fault('Invalid AS5600 raw-angle response')

        return (((data[0] << 8) | data[1]) & 4095) * 360.0/4096.0

    def close(self):

        try:

            self.bus.write_byte(0x70, self.saved_mask)

        finally:

            self.bus.close()



class Motor:

    def __init__(self, pins, polarity, factory=None):

        if factory is None:

            from gpiozero import OutputDevice

            factory = OutputDevice

        self.outputs = []

        self.phase = 0

        self.polarity = polarity

        try:

            for pin in pins:

                self.outputs.append(factory(pin, initial_value=False))

        except BaseException:

            self.close()

            raise

    def pulse(self, direction):

        # ONE phase advance per half-step, not all eight states per counted step.

        self.phase = (self.phase + self.polarity*direction) % len(SEQ)

        for output, value in zip(self.outputs, SEQ[self.phase]):

            output.value = value

    def close(self):

        errors = []

        for output in self.outputs:

            for operation in (output.off, output.close):

                try:

                    operation()

                except Exception as exc:

                    errors.append(str(exc))

        self.outputs.clear()

        if errors:

            print('GPIO cleanup errors: '+ '; '.join(errors), file=sys.stderr)



class Hardware:

    def __init__(self, args, calibration):

        self.args, self.calibration = args, calibration

        self.sensors = None

        self.motors = {}

        self.roll_estimate = args.roll_start_angle

        self.clock, self.sleep = time.monotonic, time.sleep

        try:

            self.sensors = Sensors()

            # Sensor/position preflight happens BEFORE any motor GPIO is opened.

            for axis in PINS:

                bounded(self.position(axis), axis+' starting angle', -LIMIT-.3, LIMIT+.3)

            for axis, sign in [('roll', args.motor_a_sign), ('pitch', args.motor_b_sign)]:

                self.motors[axis] = Motor(PINS[axis], sign)

        except BaseException:

            self.close()

            raise

    def position(self, axis):

        channel = PITCH_CHANNEL if axis == 'pitch' else ROLL_CHANNEL

        if channel is None:

            return self.roll_estimate

        sign = self.args.pitch_sign if axis == 'pitch' else self.args.roll_sign

        return sign * wrap(self.sensors.raw(channel) - self.calibration[axis]['zero_degrees'])

    def pulse(self, axis, direction):

        self.motors[axis].pulse(direction)

        if axis == 'roll' and ROLL_CHANNEL is None:

            self.roll_estimate += direction/self.args.steps_per_degree

    def close(self):

        for motor in self.motors.values():

            motor.close()

        self.motors.clear()

        if self.sensors is not None:

            try:

                self.sensors.close()

            except Exception as exc:

                print(f'I2C cleanup error: {exc}', file=sys.stderr)

            self.sensors = None



class SimRig:

    """Ideal plant for software tests; does not model torque, backlash or gravity."""

    def __init__(self, args, pitch=0.0):

        self.args = args

        self.positions = {'pitch': pitch, 'roll': args.roll_start_angle or 0.0}

        self.now = 0.0

        self.steps = dict.fromkeys(PINS, 0)

        self.extremes = {k: [v,v] for k,v in self.positions.items()}

        self.closed = False

    def clock(self):

        return self.now

    def sleep(self, seconds):

        self.now += seconds

    def position(self, axis):

        return self.positions[axis]

    def pulse(self, axis, direction):

        self.positions[axis] += direction/self.args.steps_per_degree

        self.steps[axis] += 1

        self.extremes[axis][0] = min(self.extremes[axis][0], self.positions[axis])

        self.extremes[axis][1] = max(self.extremes[axis][1], self.positions[axis])

    def close(self):

        self.closed = True



class Controller:

    def __init__(self, rig, args):

        self.rig, self.args = rig, args

        self.position = {k: rig.position(k) for k in PINS}

        self.last_sensor = dict(self.position)

        self.last_read = rig.clock()

        self.velocity = dict.fromkeys(PINS, 0.0)

        self.credit = dict.fromkeys(PINS, 0.0)

        self.watch = {k: {'time':rig.clock(), 'steps':0.0, 'travel':0.0,

                         'sign':0, 'signed_steps':0.0, 'anchor':self.position[k],
                         'reverse_reads':0} for k in PINS}

        self.start = rig.clock()

        self.deadline = self.start + args.max_seconds

        self.last_log = -1e9

        self.log = None

        if args.log:

            self.log = open(args.log, 'x', buffering=1)

            self.log.write('seconds,stage,roll_target,pitch_target,roll_position,pitch_position,roll_feedback\n')

    def close(self):

        if self.log:

            self.log.close()

    def read_feedback(self):

        before = self.rig.clock()

        for axis in PINS:

            value = self.rig.position(axis)

            if not math.isfinite(value) or abs(value) > LIMIT+.5:

                raise Fault(f'{axis} measured position outside travel guard: {value:.3f} deg')

            elapsed = before-self.last_read

            if abs(value-self.last_sensor[axis]) > max(1.0, 2*self.args.speed*elapsed):

                raise Fault(f'{axis} feedback jumped unexpectedly')

            w = self.watch[axis]

            w['travel'] += abs(value-self.last_sensor[axis])

            sensed = axis == 'pitch' or ROLL_CHANNEL is not None

            if sensed and w['sign'] and abs(w['signed_steps']) >= REVERSE_MIN_COMMANDED:
                opposite = (value-w['anchor'])*w['sign']
                if opposite <= -REVERSE_MIN_MEASURED:
                    w['reverse_reads'] += 1
                else:
                    w['reverse_reads'] = 0
                if w['reverse_reads'] >= REVERSE_CONFIRM_READS:
                    motor = 'b' if axis == 'pitch' else 'a'
                    sensor = 'pitch' if axis == 'pitch' else 'roll'
                    raise Fault(
                        f'{axis} encoder persistently reads opposite commanded movement: '
                        f'commanded {w["signed_steps"]:+.2f} deg, '
                        f'measured {value-w["anchor"]:+.2f} deg. '
                        f'Check --motor-{motor}-sign, --{sensor}-sign, '
                        'gear coupling and sensor mounting; increasing speed alone may not fix this.'
                    )
            else:
                w['reverse_reads'] = 0

            if before-w['time'] >= 2.0:

                if sensed and w['steps'] >= .6 and w['travel'] < .12:

                    raise Fault(f'{axis} stalled/no sensor response; check coupling, wiring and load')

                w['time'], w['steps'], w['travel'] = before, 0.0, 0.0

            self.position[axis] = self.last_sensor[axis] = value

        if self.rig.clock()-before > .25:

            raise Fault('Sensor read took over 250 ms; feedback is stale')

        self.last_read = self.rig.clock()

    def tick(self, target, feed, stage, settle=False):
        before = self.rig.clock()
        if before > self.deadline:
            raise Fault('Motion runtime limit exceeded; no blind recovery move attempted')
        if before-self.last_read >= READ_PERIOD:
            self.read_feedback()

        # Calculate both axes first, then distribute any required half-steps
        # across the tick. The old controller could only issue one step per
        # 2-ms tick, creating a hidden speed ceiling even after CLI changes.
        steps_due = {}
        directions = {}
        for axis in PINS:
            bounded(target[axis], axis+' target', -LIMIT-.000001, LIMIT+.000001)
            sensed = (PITCH_CHANNEL if axis == 'pitch' else ROLL_CHANNEL) is not None
            error = target[axis]-self.position[axis]
            if stage == 'orbit' and abs(error) > 1.5:
                raise Fault(f'{axis} tracking error exceeds 1.5 deg; reduce speed/load')
            tolerance = TOLERANCE if sensed else .51/self.args.steps_per_degree
            demand = max(-self.args.speed, min(self.args.speed, feed[axis]+KP*error))
            old_v = self.velocity[axis]
            v = 0.0 if settle and abs(error) <= tolerance else demand
            if v*old_v <= 0:
                self.credit[axis] = 0.0
            self.velocity[axis] = v
            self.credit[axis] += abs(v)*self.args.steps_per_degree*DT
            steps_due[axis] = math.floor(self.credit[axis]) if abs(v) > 1e-9 else 0
            directions[axis] = 1 if v > 0 else -1
            self.credit[axis] -= steps_due[axis]

        slots = max(steps_due.values(), default=0)
        for i in range(1, slots+1):
            for axis in PINS:
                # Evenly interleave each motor's pulses among all slots.
                count = steps_due[axis]
                if (i*count)//slots == ((i-1)*count)//slots:
                    continue
                direction = directions[axis]
                step = direction/self.args.steps_per_degree
                if abs(self.position[axis]+step) > LIMIT+.35:
                    raise Fault(f'{axis} next step would exceed the travel guard')
                self.rig.pulse(axis, direction)
                self.position[axis] += step  # Predict between encoder reads.
                w = self.watch[axis]
                if w['sign'] != direction:
                    w['sign'], w['signed_steps'], w['anchor'] = (
                        direction, 0.0, self.last_sensor[axis])
                    w['reverse_reads'] = 0
                w['signed_steps'] += step
                w['steps'] += abs(step)
            # Pace hardware pulses; if a GPIO cycle exceeds its slot, do not
            # emit an artificially fast catch-up burst.
            self.rig.sleep(max(0.0, before+(i*DT/slots)-self.rig.clock()))

        if self.log and before-self.last_log >= .1:
            self.log.write(f'{before-self.start:.4f},{stage},{target["roll"]:.4f},{target["pitch"]:.4f},'
                           f'{self.position["roll"]:.4f},{self.position["pitch"]:.4f},'
                           f'{int(ROLL_CHANNEL is not None)}\n')
            self.last_log = before
        self.rig.sleep(max(0.0, DT-(self.rig.clock()-before)))
        return all(
            abs(target[k]-self.position[k]) <= (
                TOLERANCE if (PITCH_CHANNEL if k == 'pitch' else ROLL_CHANNEL) is not None
                else .51/self.args.steps_per_degree
            ) for k in PINS
        )

    def settle(self, target):

        end = self.rig.clock()+10.0

        stable_since = None

        while self.rig.clock() < end:

            if self.tick(target, dict.fromkeys(PINS,0.0), 'settle', True):

                if stable_since is None:

                    stable_since = self.rig.clock()

                if self.rig.clock()-stable_since >= .25:

                    return

            else:

                stable_since = None

        raise Fault('Target did not settle within 10 seconds')

    def move(self, target, stage):

        self.read_feedback()

        # Quantization can leave a measured endpoint a fraction of a degree past

        # the nominal target. Begin the new reference at the legal boundary,

        # while retaining the real measured position for feedback.

        start = {k:max(-LIMIT,min(LIMIT,v)) for k,v in self.position.items()}

        duration = move_duration(max(abs(target[k]-start[k]) for k in PINS), self.args.speed)

        for i in range(math.ceil(duration/DT)):

            u = min(1.0, i*DT/duration)

            pos = {k:start[k]+(target[k]-start[k])*ease(u) for k in PINS}

            vel = {k:(target[k]-start[k])*ease_derivative(u)/duration for k in PINS}

            self.tick(pos, vel, stage)

        self.settle(target)

    def orbit(self):

        omega,ramp,flat = orbit_parameters(self.args.angle,self.args.speed,self.args.rotations)

        for i in range(math.ceil((2*ramp+flat)/DT)):

            pos,vel = orbit_reference(i*DT,self.args.angle,omega,ramp,flat)

            self.tick(pos,vel,'orbit')

        self.settle({'roll':self.args.angle,'pitch':0.0})

    def run(self):

        print('Home: B uses channel 7; '+('A uses channel 4.' if ROLL_CHANNEL is not None

                                        else 'A uses your declared angle, OPEN LOOP.'))

        self.move({'roll':0.0,'pitch':0.0},'home')

        if self.args.function == 1:

            self.move({'roll':self.args.angle,'pitch':0.0},'approach')

            self.orbit()

            target = {'roll':0.0,'pitch':0.0}

            self.move(target,'return_home')

        else:

            target = {'roll':self.args.angle,'pitch':0.0}

            self.move(target,'tilt_A')

        self.read_feedback()

        print('Final: '+', '.join(f'{k}={self.position[k]:+.3f} deg' for k in PINS))

        hold = 0 if self.args.simulate else self.args.hold_seconds

        if hold != 0:

            print('Holding final pose; Ctrl-C releases coils.' if hold < 0 else f'Holding {hold:g} seconds.')

            # Deliberate hold is excluded from motion-runtime limit; sensor guards remain active.

            self.deadline = float('inf')

            end = self.rig.clock()+hold

            while hold < 0 or self.rig.clock() < end:

                self.tick(target,dict.fromkeys(PINS,0.0),'hold',True)



def load_home(path):

    try:

        data = json.loads(path.read_text())

    except FileNotFoundError as exc:

        raise Fault('No home calibration. Manually level both axes, then run --set-home before movement') from exc

    if data.get('schema') != 1:

        raise Fault('Invalid calibration format; run --set-home again')

    for axis,channel in [('pitch',PITCH_CHANNEL),('roll',ROLL_CHANNEL)]:

        if channel is None:

            continue

        entry = data.get(axis,{})

        if entry.get('channel') != channel:

            raise Fault(f'Home calibration missing/wrong channel for {axis}; run --set-home')

        bounded(entry.get('zero_degrees'),axis+' home zero',0,360)

    return data



@contextmanager

def hardware_lock():

    # Also honored by the existing dual_axis controllers. Old original scripts do NOT honor it.

    import fcntl

    path = Path.home()/'.cache/group6-tilt/motors.lock'

    path.parent.mkdir(parents=True,exist_ok=True)

    with path.open('a') as handle:

        try:

            fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)

        except BlockingIOError as exc:

            raise Fault('Another controller is using the motor/mux lock') from exc

        yield



def make_parser():

    p = argparse.ArgumentParser(description=__doc__)

    action = p.add_mutually_exclusive_group(required=True)

    action.add_argument('--function',type=int,choices=(1,2))

    action.add_argument('--status',action='store_true',help='read active sensors only, no GPIO')

    action.add_argument('--set-home',action='store_true',help='with axes MANUALLY LEVEL, save sensor zero; no movement')

    mode = p.add_mutually_exclusive_group()

    mode.add_argument('--execute',action='store_true',help='enable real motor movement')

    mode.add_argument('--simulate',action='store_true',help='ideal simulated test; no hardware')

    p.add_argument('--angle',type=float,default=5,help='output degrees: amplitude (1), signed roll target (2)')

    p.add_argument('--speed',type=float,default=8,help='requested maximum output deg/sec per axis (default: 8; no fixed software maximum)')

    p.add_argument('--rotations','--cycles',type=int,default=3,help='complete orbital rocking cycles (1–100)')

    p.add_argument('--roll-start-angle',type=float,help='legacy open-loop option; ignored while roll feedback is enabled')

    p.add_argument('--motor-a-sign',type=int,choices=(-1,1),default=1)

    p.add_argument('--motor-b-sign',type=int,choices=(-1,1),default=1)

    p.add_argument('--pitch-sign',type=int,choices=(-1,1),default=1)

    p.add_argument('--roll-sign',type=int,choices=(-1,1),default=1)

    p.add_argument('--steps-per-rev',type=float,default=4096,help='half-steps per motor-output revolution, nominal 28BYJ-48')

    p.add_argument('--hold-seconds',type=float,default=None,help='-1 hold until Ctrl-C; defaults: shake 0, tilt -1')

    p.add_argument('--max-seconds',type=float,default=1800,help='motion deadline, excluding final hold')

    p.add_argument('--calibration',type=Path,default=Path(__file__).resolve().with_name('plate_home.json'))

    p.add_argument('--log',type=Path,help='optional CSV with roll-feedback flag; must be a new file')

    return p



def validate(args):

    if not math.isfinite(args.speed) or args.speed < .1:
        raise ValueError('speed must be finite and at least 0.1 output deg/s')

    bounded(args.angle,'angle',-LIMIT,LIMIT)

    bounded(args.steps_per_rev,'steps-per-rev',1000,10000)

    bounded(args.max_seconds,'max-seconds',10,7200)

    args.steps_per_degree = args.steps_per_rev*4/360  # 12T input -> 48T output.

    if args.hold_seconds is None:

        args.hold_seconds = -1 if args.function == 2 else 0

    if args.hold_seconds != -1:

        bounded(args.hold_seconds,'hold-seconds',0,7200)

    if not 1 <= args.rotations <= 100:

        raise ValueError('rotations must be between 1 and 100')

    if args.function == 1 and args.angle <= 0:

        raise ValueError('Function 1 amplitude must be positive')

    if args.roll_start_angle is not None:

        bounded(args.roll_start_angle,'roll-start-angle',-LIMIT,LIMIT)

    if args.function and ROLL_CHANNEL is None and args.roll_start_angle is None:

        raise ValueError('Channel 4 is disabled: supply --roll-start-angle with the manually established CURRENT '

                         'roll angle. Use 0 only after manually leveling roll. Unknown roll cannot auto-home.')

    if (args.status or args.set_home) and (args.execute or args.simulate):

        raise ValueError('--status/--set-home already read hardware without moving; omit --execute/--simulate')

    if args.log and args.log.exists():

        raise ValueError('Log file already exists; choose a new filename')

    if args.function:

        worst_home = move_duration(15,args.speed)+10

        if args.function == 1:

            _,ramp,flat = orbit_parameters(args.angle,args.speed,args.rotations)

            estimate = worst_home+2*move_duration(args.angle,args.speed)+2*ramp+flat+30

        else:

            estimate = worst_home+move_duration(abs(args.angle),args.speed)+10

        if estimate > args.max_seconds:

            raise ValueError(f'Conservative run estimate {estimate:.1f}s exceeds --max-seconds {args.max_seconds:g}; '

                             'reduce cycles/range or explicitly increase the deadline')



def sensor_action(args):

    with hardware_lock():

        sensors = Sensors()

        try:

            entries = {}

            for axis,channel in [('pitch',PITCH_CHANNEL),('roll',ROLL_CHANNEL)]:

                if channel is None:

                    print('A/roll: channel 4 DISABLED; no automatic sensor homing.')

                    continue

                values = []

                for _ in range(12 if args.set_home else 1):

                    values.append(sensors.raw(channel))

                    if args.set_home:

                        time.sleep(.02)

                mean = (values[0]+sum(wrap(v-values[0]) for v in values)/len(values)) % 360

                if max(abs(wrap(v-mean)) for v in values) > .4:

                    raise Fault('Sensor moved during home capture; hold the axes still and retry')

                print(f'{axis}: channel {channel}, healthy magnet, raw angle {mean:.3f} deg')

                if not args.set_home and args.calibration.exists():

                    reference = load_home(args.calibration)[axis]['zero_degrees']

                    sign = args.pitch_sign if axis == 'pitch' else args.roll_sign

                    print(f'  Calibrated {axis}: {sign*wrap(mean-reference):+.3f} deg from saved home')

                entries[axis] = {'channel':channel,'zero_degrees':mean}

            if args.set_home:

                data = {'schema':1,'captured_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**entries}

                if args.calibration.exists():

                    backup = args.calibration.with_name(args.calibration.name+f'.{time.time_ns()}.bak')

                    backup.write_bytes(args.calibration.read_bytes())

                temp = args.calibration.with_suffix('.tmp')

                temp.write_text(json.dumps(data,indent=2)+'\n')

                temp.replace(args.calibration)

                print(f'Saved {args.calibration}; assumes the axes were physically LEVEL. No motor moved.')

        finally:

            sensors.close()



def perform(args, rig):

    controller = None

    try:

        controller = Controller(rig,args)

        controller.run()

    finally:

        rig.close()

        if controller:

            controller.close()



def main(argv=None):

    p = make_parser()

    args = p.parse_args(argv)

    try:

        validate(args)

    except ValueError as exc:

        p.error(str(exc))

    def terminated(_signum,_frame):

        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM,terminated)

    try:

        if args.status or args.set_home:

            sensor_action(args)

            return 0

        print(f'Function {args.function}: {args.angle:g} OUTPUT degrees, requested speed {args.speed:g} OUTPUT deg/s.')

        print(f'A/roll BCM{PINS["roll"]}; B/pitch BCM{PINS["pitch"]}; pitch ch7; roll channel={ROLL_CHANNEL}.')

        if not args.execute and not args.simulate:

            print('PREVIEW ONLY: add --execute for movement or --simulate for a hardware-free test.')

            return 0

        if args.simulate:

            rig = SimRig(args)

            perform(args,rig)

            print(f'SIMULATION ONLY: pulses={rig.steps}, extrema={rig.extremes}, duration={rig.now:.2f}s.')

        else:

            calibration = load_home(args.calibration)

            with hardware_lock():

                perform(args,Hardware(args,calibration))

        print('Coils released; the pose may settle. Enabled sensors are reread before the next hardware move.')

        return 0

    except KeyboardInterrupt:

        print('Stopped; cleanup attempted, coils released. Support the trays; no blind homing.',file=sys.stderr)

        return 130

    except Exception as exc:

        print(f'ERROR: {exc}. No blind recovery movement attempted.',file=sys.stderr)

        return 1



if __name__ == '__main__':

    raise SystemExit(main())