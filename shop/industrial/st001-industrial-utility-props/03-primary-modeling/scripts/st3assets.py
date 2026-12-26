"""ST001 Stage 03 - the 30 assets. Component names = Stage 02 manifest part names.
Parts are added in seating order: every later part is trimmed by the envelopes of earlier ones, so parts
meet face to face instead of overlapping."""
import math
import numpy as np
from st3lib import *

FL = {"DN100": dict(od=.220, pcd=.180, thk=.020, rf=.158, rfh=.003, pipe_od=.1143, wall=.0036),
      "DN80": dict(od=.200, pcd=.160, thk=.020, rf=.138, rfh=.003, pipe_od=.0889, wall=.0032)}
P = .1143 / 2
PI_ = P - .0036          # DN100 bore radius
S = .25
BACK = .023              # mating face -> flange back face


class Asset:
    def __init__(s, aid):
        s.aid, s.parts, s.origins, s.axes, s.flanges, s.decals = aid, [], {}, {}, {}, set()

    def add(s, name, solid, env=None, origin=None, trim=True):
        s.parts.append([name, solid, env if env is not None else solid, trim])
        if origin is not None:
            s.origins[name] = tuple(origin)

    def flange(s, name, face, out, dn="DN100"):
        f = FL[dn]
        face, o = np.asarray(face, float), np.asarray(out, float)
        ri, t, h = f["pipe_od"] / 2 - f["wall"], f["thk"], f["rfh"]
        disc = revolve([(ri, -h - t), (f["od"] / 2 - .002, -h - t), (f["od"] / 2, -h - t + .002),
                        (f["od"] / 2, -h - .002), (f["od"] / 2 - .002, -h), (f["rf"] / 2, -h),
                        (f["rf"] / 2, 0), (ri, 0)], face, o, 64)
        up = np.array([0, 0, 1.0]) if abs(o[2]) < .9 else np.array([1.0, 0, 0])
        side = np.cross(o, up)
        holes, bolts = [], []
        for i in range(8):
            a = math.radians(22.5 + i * 45)
            c = face + (up * math.cos(a) + side * math.sin(a)) * f["pcd"] / 2
            holes.append(cyl(.009, c - o * .04, c + o * .01, 0, 32))
            # M16 stud and hex head from the rear; stud end stays 6 mm below the mating face
            bolts.append(cyl(.008, c - o * (h + t + .001), c - o * .006, .001, 24))
            bolts.append(hexprism(.012, c - o * (h + t + .012), c - o * (h + t)))
        s.add(name, union([disc - union(holes)] + bolts), env=union([disc] + bolts))
        s.flanges[name] = (tuple(face), tuple(o), dn)


def pipe(p0, p1, ro=P, ri=PI_):
    return tube(ri, ro, p0, p1)


def rod(r, p0, p1, seg=24):
    return cyl(r, p0, p1, .0015, seg)


def outline_stadium(x0, z0, r0, x1, z1, r1, n=24):
    """Outline around two circles (belt path), x1 > x0."""
    d = math.hypot(x1 - x0, z1 - z0)
    base = math.atan2(z1 - z0, x1 - x0)
    off = math.acos((r0 - r1) / d)
    pts = [(x0 + r0 * math.cos(a), z0 + r0 * math.sin(a)) for a in np.linspace(base + off, base + 2 * math.pi - off, n)]
    pts += [(x1 + r1 * math.cos(a), z1 + r1 * math.sin(a)) for a in np.linspace(base - off, base + off, n)]
    return pts


# ---------------------------------------------------------------- A
def A01(a):
    a.flange("Flange_Suction", (-.55, 0, .30), (-1, 0, 0))
    a.flange("Flange_Discharge", (-.22, 0, .61), (0, 0, 1), "DN80")
    base = box((1.10, .42, .08), (0, 0, .04), .008)
    for x in (-.50, .50):
        for y in (-.17, .17):
            base -= cyl(.012, (x, y, -.01), (x, y, .09), 0, 16)
    a.add("BaseFrame", base)
    volute_env = cyl(.20, (-.30, 0, .30), (-.14, 0, .30), .02, 64)
    volute = volute_env - cyl(.17, (-.275, 0, .30), (-.165, 0, .30), 0, 64)
    volute -= cyl(PI_, (-.31, 0, .30), (-.25, 0, .30)) + cyl(.04125, (-.22, 0, .30), (-.22, 0, .52)) + cyl(.030, (-.19, 0, .30), (-.10, 0, .30))
    a.add("VoluteCasing", volute, env=volute_env - cyl(.04125, (-.22, 0, .45), (-.22, 0, .52)))
    a.add("SuctionNozzle", pipe((-.55 + BACK, 0, .30), (-.29, 0, .30)))
    a.add("DischargeNeck", tube(.04125, .04445, (-.22, 0, .46), (-.22, 0, .61 - BACK)))
    parts = [cyl(.16, (.02, 0, .30), (.42, 0, .30), .012, 64), cyl(.144, (.42, 0, .30), (.492, 0, .30), .015, 64)]
    for i in range(10):
        x = .02 + .40 * (i + .5) / 10
        parts.append(tube(.155, .176, (x - .008, 0, .30), (x + .008, 0, .30), .003, 64))
    motor = union(parts) - cyl(.031, (-.01, 0, .30), (.09, 0, .30))
    a.add("DriveShaft", rod(.030, (-.19, 0, .30), (.09, 0, .30), 32), origin=(-.06, 0, .30))
    a.add("Motor", motor)
    tbox = box((.144, .128, .072), (.22, 0, .492), .008) + box((.155, .14, .012), (.22, 0, .530), .004)
    a.add("TerminalBox", tbox)
    a.add("MotorFoot", box((.30, .24, .10), (.22, 0, .12), .006))
    a.add("VoluteFoot", box((.14, .28, .09), (-.22, 0, .125), .006))
    g = tube(.052, .058, (-.14, 0, .30), (.02, 0, .30)) - box((.20, .20, .10), (-.06, 0, .248), 0)
    a.add("CouplingGuard", g)


def A02(a):
    tank, env = vessel(.24, (-.6, 0, .38), (.6, 0, .38), .084, .005)
    a.add("ReceiverTank", tank, env=env)
    fr = []
    for x in (-.45, .45):
        fr.append(rod(.014, (x, -.255, .08), (x, .255, .08)))
        for y in (-.235, .235):
            fr.append(tube(.012, .08, (x, y - .025, .08), (x, y + .025, .08), .008))
        for y in (-.12, .12):
            fr.append(box((.07, .02, .12), (x, y, .13), .003))
    a.add("FootRollers", union(fr))
    a.add("DeckPlate", box((.62, .34, .08), (0, 0, .65), .006))
    motor = [cyl(.12, (-.28, 0, .82), (.02, 0, .82), .012, 48), cyl(.108, (.02, 0, .82), (.05, 0, .82), .006)]
    for i in range(8):
        x = -.28 + .30 * (i + .5) / 8
        motor.append(tube(.115, .132, (x - .007, 0, .82), (x + .007, 0, .82), .002))
    motor += [box((.108, .096, .054), (-.13, 0, .963), .006), box((.16, .18, .05), (-.13, 0, .705), .004),
              rod(.018, (-.13, 0, .82), (-.13, -.158, .82)), cyl(.06, (-.13, -.178, .82), (-.13, -.150, .82), .004)]
    a.add("Motor", union(motor))
    heads = [box((.24, .16, .06), (.18, 0, .72), .006), rod(.020, (.18, -.05, .82), (.18, -.158, .82)),
             cyl(.085, (.18, -.178, .82), (.18, -.150, .82), .004), box((.16, .11, .14), (.18, 0, .80), .008)]
    for x in (.12, .24):
        heads.append(cyl(.050, (x, 0, .84), (x, 0, .94), .004))
        for i in range(4):
            heads.append(cyl(.062, (x, 0, .862 + i * .019), (x, 0, .870 + i * .019), .002))
        heads.append(box((.10, .11, .025), (x, 0, .94), .004))
    a.add("CompressorHeads", union(heads))
    belt_o = prism(outline_stadium(-.13, .82, .066, .18, .82, .091), -.172, -.156)
    belt_i = prism(outline_stadium(-.13, .82, .060, .18, .82, .085), -.18, -.15)
    a.add("DriveBelt", belt_o - belt_i)
    g = prism(outline_stadium(-.13, .82, .09, .18, .82, .115), -.200, -.188)
    rim = prism(outline_stadium(-.13, .82, .09, .18, .82, .115), -.188, -.148) - prism(outline_stadium(-.13, .82, .082, .18, .82, .107), -.19, -.14)
    for x in (-.12, .17):
        g = g + box((.03, .014, .09), (x, -.176, .69), .002) + box((.03, .03, .02), (x, -.17, .655), .002)
    a.add("BeltGuard", g + rim)
    line = sweep([(.66, 0, .46), (.72, 0, .56), (.72, 0, .98), (.70, 0, 1.03), (.65, 0, 1.049), (.30, 0, 1.049), (.255, 0, 1.035), (.24, 0, .99), (.24, 0, .93)], .02, .016, 24)
    a.add("DischargeLine", line)
    a.add("PressureSwitch", union([rod(.014, (-.45, 0, .59), (-.45, 0, .645)), box((.08, .07, .065), (-.45, 0, .672), .006)]))


def A03(a):
    a.add("SkidBase", box((2.4, 1.0, .14), (0, 0, .07), .012) - box((.18, 1.1, .06), (-.6, 0, .05), 0) - box((.18, 1.1, .06), (.6, 0, .05), 0))
    outer = box((2.3, .95, 1.15), (0, 0, .715), .012)
    encl = outer - box((2.294, .944, 1.144), (0, 0, .715), .012) - cyl(.074, (.8, 0, 1.2), (.8, 0, 1.4))
    a.add("Enclosure", encl, env=outer)
    doors = []
    for x in (-.65, -.05, .55):
        doors.append(box((.5, .012, .85), (x, -.481, .70), .003))
    a.add("AccessDoors", union(doors), origin=(-.90, -.481, .70))
    a.add("Louvres", union([box((.45, .012, .025), (-.65, -.493, .45 + i * .055), .003) for i in range(9)]))
    hinges, handles = [], []
    for x, xh in ((-.65, -.45), (-.05, .15), (.55, .75)):
        for z in (.38, 1.02):
            hinges.append(rod(.008, (x - .256, -.483, z - .04), (x - .256, -.483, z + .04)))
        handles.append(box((.024, .022, .11), (xh, -.498, .93), .004))
    a.add("DoorHinges", union(hinges))
    a.add("DoorHandles", union(handles))
    panel = box((.24, .016, .18), (.95, -.483, .95), .004) + box((.13, .006, .07), (.95, -.494, .99), .001)
    for x in (.89, .95, 1.01):
        panel = panel + cyl(.012, (x, -.49, .90), (x, -.505, .90), .002, 20)
    a.add("ControlPanel", panel)
    a.add("PowerOutlet", union([box((.14, .016, .12), (.95, -.483, .48), .004), tube(.022, .036, (.95, -.49, .48), (.95, -.515, .48))]))
    stack = tube(.074, .08, (.8, 0, 1.29), (.8, 0, 1.5)) + tube(.074, .12, (.8, 0, 1.29), (.8, 0, 1.302))
    a.add("ExhaustStack", stack)


def A04(a):
    a.add("BaseFrame", box((2.0, 1.0, .12), (0, 0, .06), .01) - box((1.8, .8, .07), (0, 0, .09), 0))
    outer = box((1.95, .96, 1.2), (0, 0, .72), .012)
    casing = outer - box((1.944, .954, 1.194), (0, 0, .72), .012)
    a.add("Casing", casing, env=outer)
    sh, fans, guards = [], [], []
    for x in (-.65, 0, .65):
        sh.append(tube(.25, .27, (x, 0, 1.32), (x, 0, 1.45), .004, 64))
        hub = [cyl(.03, (x, 0, 1.317), (x, 0, 1.40)), cyl(.06, (x, 0, 1.37), (x, 0, 1.43), .008)]
        for i in range(5):
            an = i * 2 * math.pi / 5
            c, s_ = math.cos(an), math.sin(an)
            blade = box((.18, .075, .006), (0, 0, 0), .002).rotate((22, 0, 0)).translate((135, 0, 1400))
            hub.append(blade.rotate((0, 0, math.degrees(an))).translate((x * 1000, 0, 0)))
        fans.append(union(hub))
        for r in (.08, .15, .22):
            guards.append(torus(r, .005, (x, 0, 1.460), (0, 0, 1), 64))
        guards.append(tube(.245, .268, (x, 0, 1.45), (x, 0, 1.465)))
        for i in range(4):
            an = i * math.pi / 2 + math.pi / 4
            guards.append(rod(.006, (x, 0, 1.460), (x + .255 * math.cos(an), .255 * math.sin(an), 1.460), 12))
    a.add("FanShrouds", union(sh))
    a.add("FanGuards", union(guards))
    a.add("FanDiscs", union(fans))
    a.add("CoilLouvres", union([box((.55, .014, .025), (x, -.487, .25 + i * .07), .004) for x in (-.64, 0, .64) for i in range(14)]))
    panel = box((.015, .72, .92), (.9825, 0, .70), .004)
    for y in (-.31, .31):
        for z in (.30, 1.10):
            panel = panel + cyl(.012, (.989, y, z), (.998, y, z), .002, 16)
    a.add("ServicePanel", panel)


def A05(a):
    frame = box((1.0, .25, 1.0), (0, 0, 0), .006) - box((.94, .30, .94), (0, 0, 0), 0)
    face = box((.95, .012, .95), (0, -.119, 0), 0) - cyl(.455, (0, -.2, 0), (0, 0, 0), 0, 96)
    frame = frame + face
    for x in (-.45, .45):
        for z in (-.45, .45):
            frame -= cyl(.011, (x, -.2, z), (x, .2, z), 0, 20)
    a.add("Frame", frame)
    rings = union([torus(r, .006, (0, -.107, 0), (0, 1, 0), 72) for r in (.14, .24, .34, .44)])
    spokes = [rod(.008, (.48 * c, -.107, .48 * s_), (0, -.107, 0), 12)
              for c, s_ in ((math.cos(t), math.sin(t)) for t in (np.arange(8) * math.pi / 4))]
    spokes.append(cyl(.035, (0, -.119, 0), (0, -.095, 0)))
    a.add("GuardSpokes", union(spokes))
    a.add("GuardRings", rings)
    hub = union([cyl(.10, (0, -.07, 0), (0, .09, 0), .015), cyl(.03, (0, -.10, 0), (0, -.06, 0))])
    a.add("HubMotor", hub)
    blades = []
    for i in range(7):
        b = prism([(.085, -.035), (.30, -.085), (.40, -.055), (.41, .02), (.30, .06), (.085, .035)], -.004, .004)
        b = b.rotate((20, 0, 0)).translate((0, 10, 0))
        blades.append(b.rotate((0, i * 360 / 7, 0)))
    a.add("Blades", union(blades) + tube(.099, .115, (0, -.035, 0), (0, .055, 0)), origin=(0, .01, 0))


# ---------------------------------------------------------------- B
def cabinet(a, w, d, h, plinth, doors=1, open_plinth=False, body_name="CabinetBody", door_t=.012):
    zc = plinth + (h - plinth) / 2
    if plinth:
        pl = box((w, d, plinth), (0, 0, plinth / 2), .006)
        if open_plinth:
            pl -= box((w - .08, d - .08, plinth + .02), (0, 0, plinth / 2), 0)
        a.add("Plinth", pl)
    outer = box((w, d, h - plinth), (0, 0, zc), .006)
    body = outer - box((w - .05, d, h - plinth - .07), (0, -.004, zc), 0)
    dw = w / doors
    if doors > 1:
        body = body + box((.028, .006, h - plinth - .02), (0, -d / 2 + .003, zc), 0)
    a.add(body_name, body, env=outer)
    for i in range(doors):
        x = -w / 2 + dw * (i + .5)
        suf = "" if doors == 1 else ("_L" if i == 0 else "_R")
        hinge_x = x - (dw - .03) / 2 if i == 0 else x + (dw - .03) / 2
        hx = x + dw * .36 if i == 0 else x - dw * .36
        a.add("Door" + suf, box((dw - .03, door_t, h - plinth - .05), (x, -d / 2 - door_t / 2, zc), .003), origin=(hinge_x, -d / 2 - door_t / 2, zc))
        a.add("Handle" + suf, box((.022, .024, .14), (hx, -d / 2 - door_t - .012, zc), .005), origin=(hx, -d / 2 - door_t, zc))
    return zc


def hinges(a, w, d, h, plinth, doors):
    dw = w / doors
    out = []
    for i in range(doors):
        x = -w / 2 + dw * (i + .5)
        hx = x - (dw - .03) / 2 - .006 if i == 0 else x + (dw - .03) / 2 + .006
        for f in (.14, .86):
            z = plinth + (h - plinth) * f
            out.append(rod(.0075, (hx, -d / 2 - .0065, z - .04), (hx, -d / 2 - .0065, z + .04)))
    a.add("Hinges", union(out))


def lamps(a, w, d, h, dw, zfrac=.72, x0=None):
    out = []
    for i in range(3):
        x = (-w / 2 + dw * .3 if x0 is None else x0) + i * dw * .18
        out.append(tube(.012, .024, (x, -d / 2 - .012, h * zfrac), (x, -d / 2 - .022, h * zfrac)))
        out.append(cyl(.012, (x, -d / 2 - .012, h * zfrac), (x, -d / 2 - .035, h * zfrac), .003, 24))
    a.add("IndicatorLamps", union(out))


def B01(a):
    cabinet(a, 1.2, .5, 2.0, .10, 2, open_plinth=True)
    hinges(a, 1.2, .5, 2.0, .10, 2)
    lamps(a, 1.2, .5, 2.0, .6)
    a.add("HMIScreen", box((.30, .016, .20), (-.3, -.270, 1.7), .004) - box((.26, .008, .16), (-.3, -.278, 1.7), 0))
    plate = box((1.13, .43, .008), (0, 0, .096), 0)
    for x in (-.4, -.2, 0, .2, .4):
        plate = plate - cyl(.03, (x, 0, .05), (x, 0, .15))
    a.add("CableGlandPlate", plate)


def B02(a):
    cabinet(a, .6, .22, .9, 0, 1)
    hinges(a, .6, .22, .9, 0, 1)
    lamps(a, .6, .22, .9, .6, .80)
    lugs = []
    for x in (-.22, .22):
        for z0 in (-.015, .915):
            lugs.append(box((.05, .008, .032), (x, .106, z0), .002) - cyl(.007, (x, .05, z0), (x, .2, z0)))
    a.add("MountingLugs", union(lugs))
    a.add("CableGlands", union([tube(.014, .024, (x, 0, -.028), (x, 0, 0)) + hexprism(.028, (x, 0, -.012), (x, 0, 0)) - cyl(.014, (x, 0, -.05), (x, 0, .001)) for x in (-.16, 0, .16)]))


def B03(a):
    a.add("BaseFrame", box((1.2, .9, .1), (0, 0, .05), .008) - box((1.0, .5, .12), (0, 0, .05), 0) + box((1.2, .12, .1), (0, -.14, .05), .004) + box((1.2, .12, .1), (0, .14, .05), .004))
    a.add("MainTank", union([box((.9, .62, .93), (0, 0, .565), .02), box((.93, .65, .025), (0, 0, 1.0375), .004)]))
    a.add("RadiatorFins", union([box((.035, .142, .75), (-.37 + i * .106, side * .381, .55), .008) for side in (-1, 1) for i in range(8)]))
    bush, caps = [], []
    for x in (-.28, 0, .28):
        parts = [cyl(.035, (x, 0, 1.049), (x, 0, 1.35), .004)]
        for i in range(4):
            parts.append(cyl(.06, (x, 0, 1.10 + i * .055), (x, 0, 1.125 + i * .055), .008))
        bush.append(union(parts))
        caps.append(union([hexprism(.028, (x, 0, 1.35), (x, 0, 1.372)), rod(.010, (x, 0, 1.372), (x, 0, 1.395))]))
    a.add("Bushings", union(bush))
    a.add("TerminalCaps", union(caps))
    a.add("LiftingLugs", union([torus(.028, .009, (x, y, 1.072), (0, 1, 0), 32) for x in (-.40, .40) for y in (-.24, .24)]))
    a.add("EarthTerminal", union([box((.02, .06, .05), (.459, .2, .15), .003), rod(.009, (.46, .2, .15), (.49, .2, .15))]))


def B04(a):
    outer = box((.4, .16, .4), (0, 0, .2), .012)
    a.add("BoxBody", outer - box((.37, .16, .37), (0, -.014, .2), 0), env=outer)
    a.add("Cover", box((.385, .016, .385), (0, -.088, .2), .006))
    a.add("CoverScrews", union([cyl(.011, (x, -.096, z), (x, -.103, z), .002, 20) - box((.016, .004, .003), (x, -.103, z), 0) for x in (-.16, .16) for z in (.04, .36)]))
    a.add("CoverLatch", box((.03, .016, .08), (.17, -.104, .2), .005), origin=(.17, -.096, .2))
    a.add("CableGlands", union([(cyl(.025, (x, 0, -.06), (x, 0, 0), .004) + hexprism(.032, (x, 0, -.02), (x, 0, 0))) - cyl(.012, (x, 0, -.08), (x, 0, .001)) for x in (-.12, 0, .12)]))


def B05(a):
    # Conduits and clamp rail moved to the REAR of the cabinet (approved decision):
    # both cabinet doors swing outward from the front and must not meet any cable-routing part.
    # Body dimensions unchanged; conduits keep their bottom entry (z = 0 .. .62 m).
    cabinet(a, .9, .4, 1.8, .10, 2)
    hinges(a, .9, .4, 1.8, .10, 2)
    xs = [-.33 + i * .13 for i in range(6)]
    yr = .245                  # rear face of body is y = +.200
    a.add("CableConduits", union([tube(.022, .03, (x, yr, 0), (x, yr, .62), .002, 32) for x in xs]))
    cl = [box((.905, .006, .04), (0, .212, .55), .001)]
    cl += [box((.010, .012, .04), (x, .206, .55), .001) for x in (-.4455, .4455)]
    cl += [tube(.030, .037, (x, yr, .53), (x, yr, .57)) for x in xs]
    a.add("ConduitClamps", union(cl))


# ---------------------------------------------------------------- C
def C01(a):
    a.flange("Flange_P1", (0, 0, 0), (-1, 0, 0))
    a.flange("Flange_P2", (1, 0, 0), (1, 0, 0))
    hole = cyl(.0105, (.5, 0, 0), (.5, 0, .12), 0, 48)
    a.add("PipeBody", pipe((BACK, 0, 0), (1 - BACK, 0, 0)) - hole, env=cyl(P, (BACK, 0, 0), (1 - BACK, 0, 0), 0))
    a.add("GaugeBoss", cyl(.022, (.5, 0, .04), (.5, 0, P + .035), .002) - hole - cyl(PI_, (.4, 0, 0), (.6, 0, 0), 0))
    plug = union([hexprism(.016, (.5, 0, P + .035), (.5, 0, P + .047)), cyl(.0105, (.5, 0, P + .023), (.5, 0, P + .036), 0, 48)])
    a.add("GaugePlug", plug, trim=False, origin=(.5, 0, P + .035))


def arc(n=24):
    R = .152
    st = S - R
    return [(BACK, 0, 0)] + [(st + R * math.sin(t), 0, R - R * math.cos(t)) for t in np.linspace(0, math.pi / 2, n)] + [(S, 0, S - BACK)]


def C02(a):
    a.flange("Flange_P1", (0, 0, 0), (-1, 0, 0))
    a.flange("Flange_P2", (S, 0, S), (0, 0, 1))
    a.add("ElbowBody", sweep(arc(), P, PI_, 48))


def tee(a, run_name, branch_name, branches):
    L = 2 * S
    run_o = cyl(P, (BACK, 0, 0), (L - BACK, 0, 0), 0)
    run_i = cyl(PI_, (0, 0, 0), (L, 0, 0), 0)
    bo = union([cyl(P, (S, 0, 0), (S, 0, b * (S - BACK)), 0) for b in branches])
    bi = union([cyl(PI_, (S, 0, 0), (S, 0, b * S), 0) for b in branches])
    a.add(run_name, run_o - run_i - bi, env=run_o)
    a.add(branch_name, bo - bi - run_i)


def C03(a):
    a.flange("Flange_P1", (0, 0, 0), (-1, 0, 0))
    a.flange("Flange_P2", (2 * S, 0, 0), (1, 0, 0))
    a.flange("Flange_P3", (S, 0, S), (0, 0, 1))
    tee(a, "TeeRun", "TeeBranch", (1,))


def C04(a):
    a.flange("Flange_P1_DN100", (0, 0, 0), (-1, 0, 0))
    a.flange("Flange_P2_DN80", (S, 0, 0), (1, 0, 0), "DN80")
    r, ri = .0889 / 2, .0889 / 2 - .0032
    a.add("ReducerBody", revolve([(PI_, BACK), (P, BACK), (P, .07), (r, .18), (r, S - BACK), (ri, S - BACK), (ri, .18), (PI_, .07)], (0, 0, 0), (1, 0, 0), 64))


def C05(a):
    a.flange("Flange_P1", (0, 0, 0), (-1, 0, 0))
    a.flange("Flange_P2", (2 * S, 0, 0), (1, 0, 0))
    a.flange("Flange_P3", (S, 0, S), (0, 0, 1))
    a.flange("Flange_P4", (S, 0, -S), (0, 0, -1))
    tee(a, "CrossRun", "CrossBranch", (1, -1))


# ---------------------------------------------------------------- D
def inline_ends(a):
    a.flange("Flange_P1", (0, 0, 0), (-1, 0, 0))
    a.flange("Flange_P2", (S, 0, 0), (1, 0, 0))


BORE = lambda: cyl(PI_, (-.01, 0, 0), (.26, 0, 0), 0)


def D01(a):
    inline_ends(a)
    stem_hole = cyl(.014, (.125, 0, .10), (.125, 0, .50), 0, 24)
    outer = union([cyl(.066, (BACK, 0, 0), (S - BACK, 0, 0), .006), box((.11, .17, .24), (.125, 0, .08), .012)])
    cavity = BORE() + box((.04, .12, .19), (.125, 0, .08), 0)
    a.add("ValveBody", outer - cavity - stem_hole, env=outer - cavity - stem_hole)
    a.add("Gate", box((.026, .108, .085), (.125, 0, .112), .004), origin=(.125, 0, .112))
    a.add("Stem", rod(.014, (.125, 0, .154), (.125, 0, .52)), origin=(.125, 0, .46))
    bonnet = union([cyl(.085, (.125, 0, .20), (.125, 0, .222), .003), cyl(.055, (.125, 0, .222), (.125, 0, .252), .006)])
    bonnet = bonnet - stem_hole
    bonnet = bonnet + union([hexprism(.009, (.125 + .072 * math.cos(t), .072 * math.sin(t), .222), (.125 + .072 * math.cos(t), .072 * math.sin(t), .234)) for t in np.arange(8) * math.pi / 4 + math.pi / 8])
    a.add("Bonnet", bonnet)
    yoke = union([box((.025, .018, .17), (.125, y, .33), .004) for y in (-.05, .05)] + [box((.05, .14, .025), (.125, 0, .42), .005)])
    a.add("Yoke", yoke - stem_hole)
    w = [torus(.125, .011, (.125, 0, .46), (0, 0, 1), 64), cyl(.028, (.125, 0, .445), (.125, 0, .478), .004)]
    w += [rod(.008, (.125, 0, .46), (.125 + .125 * math.cos(t), .125 * math.sin(t), .46), 16) for t in np.arange(4) * math.pi / 2]
    a.add("Handwheel", union(w), origin=(.125, 0, .46))


def D02(a):
    inline_ends(a)
    outer = cyl(.085, (BACK, 0, 0), (S - BACK, 0, 0), .008, 64)
    bore = BORE()
    a.add("Stem", rod(.012, (.125, 0, -.068), (.125, 0, .28)), origin=(.125, 0, 0))
    hole = cyl(.012, (.125, 0, -.072), (.125, 0, .3), 0, 24)
    # ring-spanner pockets (r 19 mm, 30 mm deep) behind every M16 head, both flanges
    pcd = FL["DN100"]["pcd"] / 2
    pockets = union([cyl(.019, (x0, pcd * math.cos(t), pcd * math.sin(t)), (x0 + .030, pcd * math.cos(t), pcd * math.sin(t)), 0, 32)
                     for x0 in (BACK, S - BACK - .030) for t in np.radians(22.5 + 45 * np.arange(8))])
    body = outer - bore - hole - pockets
    a.add("ValveBody", body, env=body)
    disc = cyl(.050, (.125, -.005, 0), (.125, .005, 0), .003, 64)
    a.add("Disc", disc, origin=(.125, 0, 0))
    neck = union([cyl(.035, (.125, 0, .06), (.125, 0, .20), .004), box((.09, .09, .02), (.125, 0, .21), .004)])
    a.add("Neck", neck - hole - outer)
    a.add("Lever", box((.04, .30, .022), (.125, -.13, .27), .006))
    a.add("LeverGrip", cyl(.018, (.125, -.30, .27), (.125, -.20, .27), .005))
    a.origins["Lever"] = a.origins["LeverGrip"] = (.125, 0, .27)


def D03(a):
    a.flange("Flange_Inlet", (0, 0, 0), (0, 0, -1))
    a.flange("Flange_Outlet", (S, 0, S), (1, 0, 0))
    cham_o = union([cyl(P, (0, 0, BACK), (0, 0, S), 0), dome(.095, .095, 0, (0, 0, S), (0, 0, 1)), dome(.095, .095, 0, (0, 0, S), (0, 0, -1))])
    cham_i = union([cyl(PI_, (0, 0, 0), (0, 0, S), 0), dome(.080, .080, 0, (0, 0, S), (0, 0, 1)), dome(.080, .080, 0, (0, 0, S), (0, 0, -1)), cyl(PI_, (0, 0, S), (S, 0, S), 0)])
    a.add("InletBody", cham_o - cham_i, env=cham_o)
    a.add("OutletBranch", pipe((0, 0, S), (S - BACK, 0, S)) - cham_i)
    bon = union([cyl(.070, (0, 0, .30), (0, 0, .52), .008), cyl(.082, (0, 0, .33), (0, 0, .352), .004), cyl(.045, (0, 0, .52), (0, 0, .60), .005)])
    a.add("SpringBonnet", bon)
    a.add("Cap", union([cyl(.026, (0, 0, .60), (0, 0, .625), .003), cyl(.018, (0, 0, .625), (0, 0, .66), .004)]))
    lever = union([box((.11, .012, .010), (.050, -.022, .645), .002), box((.012, .030, .010), (0, -.020, .645), .002)])
    a.add("TestLever", lever, origin=(0, -.018, .645))


def D04(a):
    a.add("ThreadStem", cyl(.0105, (0, 0, -.014), (0, 0, 0), .0015))
    a.add("HexNut", hexprism(.016, (0, 0, 0), (0, 0, .03)))
    a.add("Neck", cyl(.009, (0, 0, .03), (0, 0, .055), .001))
    case_o = cyl(.052, (0, -.02, .10), (0, .02, .10), .006, 64)
    a.add("Case", case_o - cyl(.046, (0, -.03, .10), (0, .006, .10), 0, 64), env=case_o - cyl(.046, (0, -.03, .10), (0, .006, .10), 0, 64))
    plate = cyl(.046, (0, .001, .10), (0, .006, .10), 0, 64)
    for t in np.linspace(math.radians(-45), math.radians(225), 11):
        plate = plate + box((.003, .0012, .008), (0, 0, .036), 0).rotate((0, 90 - math.degrees(t), 0)).translate((0, .6, 100))
    a.add("DialPlate", plate)
    needle = union([cyl(.005, (0, -.008, .10), (0, .001, .10), .0005, 20), box((.004, .0015, .040), (0, -.0075, .117), 0)])
    a.add("Needle", needle, origin=(0, -.008, .10))
    a.add("Lens", cyl(.048, (0, -.023, .10), (0, -.02, .10), .001, 64))


def D05(a):
    inline_ends(a)
    outer = union([cyl(.098, (.045, 0, 0), (.205, 0, 0), .012, 64), cyl(.075, (BACK, 0, 0), (S - BACK, 0, 0), .004, 64)])
    pcd = FL["DN100"]["pcd"] / 2
    pockets = union([cyl(.019, (x0, pcd * math.cos(t), pcd * math.sin(t)), (x0 + .030, pcd * math.cos(t), pcd * math.sin(t)), 0, 32)
                     for x0 in (BACK, S - BACK - .030) for t in np.radians(22.5 + 45 * np.arange(8))])
    a.add("MeterBody", outer - BORE() - pockets)
    a.add("TransmitterNeck", cyl(.03, (.125, 0, .09), (.125, 0, .19), .002))
    a.add("MeterHousing", box((.15, .11, .11), (.125, 0, .24), .014))
    a.add("Display", box((.10, .010, .064), (.125, -.060, .248), .003) - box((.082, .006, .046), (.125, -.066, .248), 0))
    a.add("CableGland", (cyl(.014, (.19, 0, .22), (.228, 0, .22), .002) + hexprism(.018, (.20, 0, .22), (.212, 0, .22))) - cyl(.007, (.21, 0, .22), (.24, 0, .22)))


# ---------------------------------------------------------------- E
def E01(a):
    a.flange("Flange_Top", (0, 0, 2.23), (0, 0, 1))
    a.flange("Flange_Side", (-.58, 0, .75), (-1, 0, 0))
    sh, env = vessel(.45, (0, 0, .5), (0, 0, 1.9), .2025, .006)
    sh = sh - cyl(PI_, (0, 0, 1.9), (0, 0, 2.2)) - cyl(PI_, (-.55, 0, .75), (-.30, 0, .75))
    a.add("Shell", sh, env=env)
    a.add("Nozzle_Top", pipe((0, 0, 2.03), (0, 0, 2.23 - BACK)))
    a.add("Nozzle_Side", pipe((-.58 + BACK, 0, .75), (-.40, 0, .75)))
    legs = []
    for d in (45, 135, 225, 315):
        x, y = .34 * math.cos(math.radians(d)), .34 * math.sin(math.radians(d))
        legs.append(union([cyl(.04, (x, y, 0), (x, y, .55), .004), cyl(.065, (x, y, 0), (x, y, .012), .003)]))
    a.add("Legs", union(legs))
    man = union([cyl(.11, (.24, 0, 1.95), (.24, 0, 2.115), .003), cyl(.13, (.24, 0, 2.115), (.24, 0, 2.14), .005)])
    man = man + union([hexprism(.011, (.24 + .112 * math.cos(t), .112 * math.sin(t), 2.14), (.24 + .112 * math.cos(t), .112 * math.sin(t), 2.152)) for t in np.arange(8) * math.pi / 4])
    a.add("Manway", man)
    a.add("DrainPlug", union([cyl(.03, (0, 0, .25), (0, 0, .31), .003), hexprism(.04, (0, 0, .235), (0, 0, .262))]))


def E02(a):
    a.flange("Flange_Top", (0, 0, 1.58), (0, 0, 1))
    a.flange("Flange_End", (1.25, 0, .65), (1, 0, 0))
    sh, env = vessel(.55, (-.95, 0, .9), (.95, 0, .9), .1925, .006)
    sh = sh - cyl(PI_, (0, 0, 1.3), (0, 0, 1.6)) - cyl(PI_, (.9, 0, .65), (1.24, 0, .65))
    a.add("Shell", sh, env=env)
    a.add("Nozzle_Top", pipe((0, 0, 1.40), (0, 0, 1.58 - BACK)))
    a.add("Nozzle_End", pipe((1.05, 0, .65), (1.25 - BACK, 0, .65)))
    a.add("Saddles", union([box((.18, .95, .42), (x, 0, .21), .01) for x in (-.65, .65)]))
    lad = [rod(.016, (x, -.62, 0), (x, -.62, 1.45)) for x in (-.22, .22)]
    lad += [rod(.012, (-.22, -.62, .18 + i * .17), (.22, -.62, .18 + i * .17), 16) for i in range(8)]
    a.add("Ladder", union(lad))
    br = []
    for x in (-.22, .22):
        for z in (.62, 1.18):
            br.append(box((.03, .19, .012), (x, -.525, z), .002))
            br.append(box((.075, .010, .075), (x, -.543 if z == .62 else -.474, z), .002))
    a.add("LadderBrackets", union(br))
    man = union([cyl(.15, (.45, 0, 1.38), (.45, 0, 1.475), .003), cyl(.175, (.45, 0, 1.475), (.45, 0, 1.50), .005)])
    man = man + union([hexprism(.012, (.45 + .155 * math.cos(t), .155 * math.sin(t), 1.50), (.45 + .155 * math.cos(t), .155 * math.sin(t), 1.512)) for t in np.arange(8) * math.pi / 4])
    a.add("Manway", man)


def E03(a):
    pal = box((1.2, 1.0, .14), (0, 0, .07), .01)
    for x in (-.3, .3):
        pal -= box((.28, 1.1, .075), (x, 0, .06), 0)
    a.add("Pallet", pal)
    outer = box((1.12, .92, .94), (0, 0, .61), .05)
    a.add("Bottle", outer - box((1.11, .91, .93), (0, 0, .61), .045) - cyl(.07, (0, 0, 1.0), (0, 0, 1.2)), env=outer)
    a.add("FillCap", tube(.07, .09, (0, 0, 1.08), (0, 0, 1.12)) + cyl(.095, (0, 0, 1.12), (0, 0, 1.15), .006))
    a.add("DrainValve", union([cyl(.04, (0, -.44, .24), (0, -.53, .24), .003), cyl(.028, (0, -.53, .24), (0, -.56, .24), .003), box((.02, .02, .08), (0, -.50, .29), .004)]))
    cage = []
    cr = lambda p, q: cyl(.011, p, q, 0, 12)
    for x in (-.59, -.3, 0, .3, .59):
        for y in (-.49, .49):
            cage.append(cr((x, y, .14), (x, y, 1.12)))
    for y in (-.25, 0, .25):
        for x in (-.59, .59):
            cage.append(cr((x, y, .14), (x, y, 1.12)))
    for z in (.4, .7, 1.12):
        for y in (-.49, .49):
            cage.append(cr((-.601, y, z), (.601, y, z)))
        for x in (-.59, .59):
            cage.append(cr((x, -.501, z), (x, .501, z)))
    # feet and edge tie-strips that actually hold the cage down and against the bottle
    cage += [box((.045, .045, .012), (x, y, .146), .002) for x in (-.575, .575) for y in (-.475, .475)]
    cage += [box((1.19, .045, .012), (0, y, 1.086), .002) for y in (-.25, .25)]
    a.add("Cage", union(cage))


def E04(a):
    a.flange("Flange_In", (-.33, 0, .55), (-1, 0, 0))
    a.flange("Flange_Out", (.33, 0, 1.05), (1, 0, 0))
    base = box((.45, .45, .04), (0, 0, .02), .006)
    for x in (-.18, .18):
        for y in (-.18, .18):
            base -= cyl(.012, (x, y, -.01), (x, y, .05), 0, 16)
    a.add("BasePlate", base)
    outer = cyl(.19, (0, 0, .38), (0, 0, 1.25), .002, 64)
    sh = outer - cyl(.184, (0, 0, .386), (0, 0, 1.26), 0, 64) - cyl(PI_, (-.30, 0, .55), (0, 0, .55)) - cyl(PI_, (0, 0, 1.05), (.30, 0, 1.05))
    a.add("Shell", sh, env=outer)
    a.add("Legs", union([box((.04, .04, .38), (x, 0, .23), .004) for x in (-.14, .14)]))
    a.add("Nozzle_In", pipe((-.33 + BACK, 0, .55), (-.16, 0, .55)))
    a.add("Nozzle_Out", pipe((.16, 0, 1.05), (.33 - BACK, 0, 1.05)))
    ring = tube(.184, .22, (0, 0, 1.25), (0, 0, 1.30), .005, 64)
    ring = ring + union([hexprism(.012, (.205 * math.cos(t), .205 * math.sin(t), 1.30), (.205 * math.cos(t), .205 * math.sin(t), 1.315)) for t in np.arange(8) * math.pi / 4 + math.pi / 8])
    a.add("ClampRing", ring)
    a.add("Lid", dome(.19, .095, .006, (0, 0, 1.30), (0, 0, 1)))


def E05(a):
    a.flange("Flange_In", (-.80, 0, 1.66), (-1, 0, 0))
    a.flange("Flange_Out", (-.80, .25, .30), (-1, 0, 0))
    skid = box((1.7, .7, .10), (0, 0, .05), .008) - box((1.56, .12, .12), (0, -.14, .05), 0) - box((1.56, .12, .12), (0, .11, .05), 0)
    a.add("Skid", skid)
    xs = (-.55, -.08, .39)
    h_in = cyl(P, (-.80 + BACK, 0, 1.66), (.60, 0, 1.66), 0)
    bore_in = cyl(PI_, (-.80, 0, 1.66), (.594, 0, 1.66), 0) + union([cyl(.034, (x, 0, 1.55), (x, 0, 1.66), 0) for x in xs])
    a.add("Header_In", h_in - bore_in, env=h_in)
    h_out = cyl(P, (-.80 + BACK, .25, .30), (.60, .25, .30), 0)
    bore_out = cyl(PI_, (-.80, .25, .30), (.594, .25, .30), 0) + union([cyl(.034, (x, .1, .30), (x, .25, .30), 0) for x in xs])
    a.add("Header_Out", h_out - bore_out, env=h_out)
    for i, x in enumerate(xs):
        sh, env = vessel(.19, (x, 0, .22), (x, 0, 1.45), .095, .005)
        noz = tube(.034, .04, (x, 0, 1.52), (x, 0, 1.66))
        sh = sh - cyl(.034, (x, 0, 1.4), (x, 0, 1.6)) - cyl(.034, (x, .05, .30), (x, .25, .30))
        a.add(f"Vessel_{i + 1}", sh + (noz - env), env=union([env, noz]))
    sup = []
    for x in xs:
        sup.append(tube(.125, .145, (x, 0, .10), (x, 0, .22), .002))
    a.add("VesselSupports", union(sup))
    a.add("OutletBranches", union([tube(.034, .04, (x, .12, .30), (x, .25, .30)) for x in xs]))
    a.add("PanelPost", union([box((.06, .06, 1.10), (.72, 0, .65), .006), box((.12, .12, .012), (.72, 0, .106), .002)]))
    cb = union([box((.26, .14, .42), (.72, -.10, 1.15), .012), box((.22, .008, .36), (.72, -.173, 1.15), .002)])
    cb = cb + union([cyl(.012, (x, -.174, 1.27), (x, -.19, 1.27), .002, 20) for x in (.68, .72, .76)])
    a.add("ControlBox", cb)


# ---------------------------------------------------------------- F
def F01(a):
    a.add("Axle", rod(.025, (0, -.25, .36), (0, .25, .36), 32))
    hole = cyl(.025, (0, -.3, .36), (0, .3, .36), 0, 32)
    discs = []
    for y in (-.17, .17):
        d = cyl(.30, (0, y - .012, .36), (0, y + .012, .36), .006, 72) - hole
        for i in range(6):
            t = i * math.pi / 3 + math.pi / 6
            d -= cyl(.035, (.25 * math.cos(t), y - .05, .36 + .25 * math.sin(t)), (.25 * math.cos(t), y + .05, .36 + .25 * math.sin(t)), 0, 24)
        discs.append(d)
    a.add("SideDiscs", union(discs))
    a.add("Drum", cyl(.21, (0, -.158, .36), (0, .158, .36), 0, 72) - hole, origin=(0, 0, .36))
    a.add("Cable", union([torus(.222, .0125, (0, -.1375 + i * .025, .36), (0, 1, 0), 72) for i in range(12)]), origin=(0, 0, .36))
    a.add("FootBars", union([rod(.018, (x, -.248, .018), (x, .248, .018)) for x in (-.24, .24)]))
    legs = [union([rod(.018, (x, y, .018), (0, y, .36)) for x in (-.24, .24)] + [cyl(.04, (0, y - .016, .36), (0, y + .016, .36), .003)]) - hole
            for y in (-.2295, .2295)]
    a.add("Legs", union(legs))
    # crank keyed to the axle end, outboard of the leg frames so it turns 360 deg
    a.add("CrankHandle", union([cyl(.025, (0, -.262, .36), (0, -.25, .36), 0, 32), rod(.006, (0, -.256, .36), (.11, -.256, .47)),
                                rod(.006, (.11, -.256, .47), (.11, -.264, .47)), rod(.018, (.11, -.262, .47), (.11, -.31, .47))]), origin=(0, -.256, .36))


def F02(a):
    legs = [union([rod(.018, (.42 * math.cos(math.radians(d)), .42 * math.sin(math.radians(d)), .022), (0, 0, .55)),
                   cyl(.028, (.42 * math.cos(math.radians(d)), .42 * math.sin(math.radians(d)), 0), (.42 * math.cos(math.radians(d)), .42 * math.sin(math.radians(d)), .03), .004)]) for d in (90, 210, 330)]
    a.add("TripodLegs", union(legs + [cyl(.040, (0, 0, .50), (0, 0, .57), .006)]))
    a.add("Mast", rod(.022, (0, 0, .50), (0, 0, 1.55), 32))
    a.add("Crossbar", union([rod(.018, (-.28, 0, 1.55), (.28, 0, 1.55)), cyl(.032, (0, 0, 1.52), (0, 0, 1.575), .004)]))
    for x, s_ in ((-.24, "L"), (.24, "R")):
        h = box((.32, .09, .24), (x, 0, 1.70), .012) - box((.28, .03, .20), (x, -.045, 1.70), 0)
        h = h + box((.04, .04, .03), (x, 0, 1.575), .004)
        for i in range(5):
            h = h + box((.26, .014, .012), (x, .05, 1.64 + i * .03), .002)
        a.add(f"LampHousing_{s_}", h, origin=(x, 0, 1.575))
        a.add(f"Lens_{s_}", box((.283, .008, .203), (x, -.038, 1.70), .001))
    a.add("PowerCable", sweep([(.05, .012, 1.56), (.04, .028, 1.50), (.008, .029, 1.44), (0, .029, 1.35), (0, .029, .75), (0, .029, .66)], .007, seg=16))


def F03(a):
    cabinet(a, .5, .25, .65, 0, 1, body_name="BoxBody")
    hinges(a, .5, .25, .65, 0, 1)
    a.add("WarningSymbol", prism([(-.07, .39), (.07, .39), (0, .515)], -.1378, -.137))
    a.decals.add("WarningSymbol")


def F04(a):
    a.add("Hub", cyl(.05, (0, -.13, 0), (0, .09, 0), .006))
    hole = cyl(.05, (0, -.2, 0), (0, .2, 0), 0)
    bracket = box((.30, .02, .40), (0, .10, 0), .006)
    for x in (-.11, .11):
        for z in (-.16, .16):
            bracket -= cyl(.011, (x, .05, z), (x, .15, z), 0, 20)
    a.add("WallBracket", bracket)
    discs = []
    for y in (-.09, .05):
        d = cyl(.27, (0, y - .01, 0), (0, y + .01, 0), .005, 72) - hole
        for i in range(6):
            t = i * math.pi / 3 + math.pi / 6
            d -= cyl(.04, (.225 * math.cos(t), y - .05, .225 * math.sin(t)), (.225 * math.cos(t), y + .05, .225 * math.sin(t)), 0, 24)
        discs.append(d)
    a.add("ReelDiscs", union(discs))
    a.add("Drum", cyl(.19, (0, -.08, 0), (0, .04, 0), 0, 72) - hole, origin=(0, 0, 0))
    a.add("Hose", sweep([(.175, -.02, -.05), (.215, -.02, -.10), (.245, -.02, -.16), (.26, -.02, -.23), (.26, -.02, -.42)], .018, .012, 20), origin=(0, 0, 0))
    a.add("Nozzle", revolve([(.012, -.08), (.018, -.08), (.028, -.02), (.028, 0), (.012, 0)], (.26, -.02, -.42), (0, 0, 1)))
    a.add("CrankHandle", union([rod(.011, (.10, -.10, .10), (.10, -.135, .10)), rod(.017, (.10, -.135, .10), (.10, -.185, .10))]), origin=(.10, -.10, .10))
    a.origins["ReelDiscs"] = (0, 0, 0)


def F05(a):
    cabinet(a, .9, .45, 1.8, .08, 2)
    hinges(a, .9, .45, 1.8, .08, 2)
    a.add("WarningSymbol", prism([(-.30, 1.305), (-.14, 1.305), (-.22, 1.445)], -.2378, -.237))
    a.decals.add("WarningSymbol")


NAMES = [f"{g}0{i}" for g in "ABCDEF" for i in range(1, 6)]


def build(aid):
    a = Asset(aid)
    globals()[aid](a)
    # seating pass
    done, out, log = [], {}, []
    for name, solid, env, trim in a.parts:
        s = solid - union(done) if (done and trim) else solid
        pieces = s.decompose()
        keep = [p for p in pieces if p.volume() > 60.0]
        if len(keep) != len(pieces):
            log.append((aid, name, len(pieces) - len(keep), round(sum(p.volume() for p in pieces if p.volume() <= 60.0), 2)))
        if not keep:
            raise RuntimeError(f"{aid} {name}: nothing left after seating")
        out[name] = union(keep) if len(keep) > 1 else keep[0]
        done.append(env)
    return a, out, log
