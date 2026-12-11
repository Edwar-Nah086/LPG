"""Local, original procedural attack audio, independent of external assets."""
from array import array
import math
import random

KEYS = ("light", "heavy", "kick", "sweep", "upper", "air", "special", "ultimate")
CHARACTERS = {"volt": (690, 1.0), "iron": (120, .48), "shade": (280, .72), "prism": (880, 1.2)}
DURATION = {"light": .15, "heavy": .26, "kick": .20, "sweep": .28, "upper": .30,
            "air": .26, "special": .50, "ultimate": .90,
            "impact": .16, "impact_heavy": .30, "impact_ultimate": .65, "block": .14, "dash": .12,
            "pulse": .18, "round": .42, "select": .08}

def synth(key, character=None, rate=44100, channels=1):
    """Generate a bounded, non-clipping signed 16-bit buffer."""
    duration=DURATION[key]
    base, texture=CHARACTERS.get(character,(330,.85))
    rng=random.Random(sum(ord(i) for i in key+(character or "")))
    result=array("h")
    filtered=0.
    for n in range(int(rate*duration)):
        t=n/rate;u=t/duration
        attack=min(1,t/.009);fade=min(1,(duration-t)/.035)
        env=attack*fade*(1-u)**.75
        noise=rng.uniform(-1,1)
        filtered=.86*filtered+.14*noise
        if key.startswith("impact"):
            depth=0.65 if key=="impact" else 1
            phase=math.tau*(104*t-40*t*t)
            val=depth*(.76*math.sin(phase)*math.exp(-t*11)+.55*noise*math.exp(-t*29)+.52*filtered*math.exp(-t*9))
            if key=="impact_ultimate":
                val+=.65*math.sin(math.tau*(42*t+9*t*t))*math.exp(-t*4)
        elif key=="block":
            val=(.55*math.sin(math.tau*1030*t)+.3*math.sin(math.tau*1865*t)+.23*noise)*math.exp(-t*18)
        elif key in ("special","ultimate","pulse"):
            slide=base*(.62*t+(1.8 if key=="ultimate" else .7)*t*t/duration)
            phase=math.tau*slide
            val=.35*math.sin(phase)+.17*math.sin(phase*1.49)+.22*math.sin(phase*2.02)
            val+=.3*filtered + .12*noise*texture*(.5+.5*math.sin(t*math.tau*42))
            if character=="iron":val+=.46*math.sin(math.tau*55*t)
            if character=="shade":val*=.65+.35*math.sin(math.tau*13*t)
            if character=="volt":val+=.17*math.sin(phase*3.17)
            if character=="prism":val+=.16*math.sin(phase*2.99)
            if key=="ultimate":val+=.40*math.sin(math.tau*(70*t+35*t*t))
        elif key in ("select","round"):
            val=.58*math.sin(math.tau*((690 if key=="select" else 220)*t+200*t*t))
        else:
            direction=1 if key in ("upper","air") else -1
            phase=math.tau*(base*.48*t+direction*base*.18*t*t/duration)
            val=(.5*filtered+.25*noise*texture+.30*math.sin(phase))*(.55+.45*math.sin(math.pi*u))
            if key in ("kick","sweep","heavy"):val+=.24*math.sin(math.tau*76*t)*math.exp(-t*8)
        value=int(16500*env*math.tanh(val*1.4))
        result.extend([value]*channels)
    return result
