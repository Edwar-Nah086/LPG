"""Generate original, loopable metal-inspired instrumentals, entirely offline.

The riffs, drums and bass are authored here; no sampled songs or external audio.
Render at build time: python -m lpg.metal --output assets/music
"""
import argparse
import math
import random
import wave
from array import array
from functools import lru_cache
from pathlib import Path

RATE = 24000
TAU = 2*math.pi

def hz(midi):
    return 440.0 * 2**((midi-69)/12)

@lru_cache(maxsize=320)
def note(kind, midi, frames, muted=False, detune=0):
    frames=max(1,frames); f=hz(midi)*2**(detune/1200)
    phase=TAU*f/RATE
    out=array("f");lp=0.0
    for i in range(frames):
        t=i/RATE
        fade=min(1.0,i/70,max(0,(frames-i)/150))
        if kind=="guitar":
            # Paired power-chord oscillator with odd/even harmonics and saturated amp.
            a=math.sin(phase*i)
            b=math.sin(phase*i*1.498307)
            c=math.sin(phase*i*2)
            rich=.54*a+.28*b+.19*c+.14*math.sin(phase*i*3)+.075*math.sin(phase*i*5)
            # Pick transient and controlled high frequencies emulate a palm-muted chug.
            amp=math.tanh(rich*3.6)
            lp += (.24 if muted else .44)*(amp-lp)
            env=(.18+.82*math.exp(-t*13)) if muted else (.68+.32*math.exp(-t*4))
            val=lp*env*fade
        elif kind=="bass":
            val=math.tanh(1.75*(math.sin(phase*i)+.22*math.sin(phase*i*2)))*(.54+.46*math.exp(-t*5))*fade
        else:
            # Bright sustained lead, mild vibrato, amp saturation.
            p=phase*i+0.19*math.sin(TAU*5.1*t)
            val=math.tanh(2.5*(.75*math.sin(p)+.29*math.sin(p*2)+.12*math.sin(p*3)))*fade*(.75+.25*math.exp(-t*5))
        out.append(val)
    return out

@lru_cache(maxsize=16)
def drum(kind):
    lengths={"kick":.18,"snare":.19,"hat":.057,"open":.24,"crash":.46,"tom":.21}
    f=lengths[kind];frames=int(RATE*f);rng=random.Random(181+len(kind)*79)
    out=array("f");last=0
    for i in range(frames):
        t=i/RATE;noise=rng.uniform(-1,1);hp=noise-last;last=noise
        if kind=="kick":
            # Integrated pitch sweep 120 -> 46Hz, brief click.
            p=TAU*(46*t+74*(1-math.exp(-t*38))/38)
            v=.92*math.sin(p)*math.exp(-t*20)+.32*hp*math.exp(-t*110)
        elif kind=="snare":
            v=(.61*hp+.45*math.sin(TAU*175*t))*math.exp(-t*17)
        elif kind=="tom":
            v=(.88*math.sin(TAU*(88*t+36*(1-math.exp(-t*19))/19))+.2*noise)*math.exp(-t*14)
        else:
            decay={"hat":75,"open":23,"crash":10}[kind]
            v=(.47*hp+.12*math.sin(TAU*3971*t)+.09*math.sin(TAU*5193*t))*math.exp(-t*decay)
        out.append(v)
    return out

# Root intervals and lead patterns give each track its own signature groove.
TRACKS = {
    "menu": (142, 40, (0,0,3,5,0,7,5,3,0,0,10,7,5,3,2,0), (12,15,17,19,17,15,12,10)),
    "nebula": (164, 38, (0,0,1,3,0,6,5,3,0,0,8,7,3,1,2,0), (12,13,15,18,17,15,13,12)),
    "ash": (152, 40, (0,0,7,5,0,3,6,5,0,0,10,7,5,3,1,0), (12,19,17,15,18,17,15,12)),
    "boreal": (176, 43, (0,0,5,3,0,7,6,3,0,0,8,5,3,2,1,0), (12,17,15,19,18,15,14,12)),
}

def render(name, output, bars=16):
    bpm,root,riff,melody=TRACKS[name]
    beat=60/bpm;frames=round(RATE*beat*4*bars)
    left=array("f",[0])*frames;right=array("f",[0])*frames
    def mix(sample, start, volume, pan=0.0):
        pos=round(start*RATE);lg=volume*(1-pan*.72);rg=volume*(1+pan*.72)
        for i,v in enumerate(sample):
            j=(pos+i)%frames
            left[j]+=v*lg;right[j]+=v*rg
    for bar in range(bars):
        t=bar*4*beat; pitch=root+riff[bar%len(riff)]
        bridge=8<=bar%16<12
        # Two detuned guitar voices, stereo-separated; alternating chugs and chords.
        for step in range(8):
            start=t+step*beat/2
            interval=(0,0,0,3,0,0,5,0)[step] if bridge else (0,0,0,0,0,0,0,2)[step]
            mute=step not in (0,4,7) or bar%4==1
            dur=beat*(.41 if mute else .5)
            for detune,pan,delay in [(-9,-.67,0),(8,.67,.011)]:
                mix(note("guitar",pitch+interval,int(dur*RATE),mute,detune),start+delay,.165,pan)
            mix(note("bass",pitch+interval-12,int(beat*.43*RATE),True),start,.13,0)
        # Kick, snare, hats; variations and a fill every fourth bar.
        for step in range(16):
            pos=t+step*beat/4
            if step%4==0 or (step%4==2 and (bar%2==0 or step>=8)) or (bridge and step%4==3):
                mix(drum("kick"),pos,.22)
            if step in (4,12): mix(drum("snare"),pos,.20,-.08)
            if step%2==0:mix(drum("open" if step==14 else "hat"),pos,.066,.32 if step%4 else -.24)
            if bar%4==3 and step>=13:mix(drum("tom"),pos,.125,(-1)**step*.32)
        if bar%4==0:mix(drum("crash"),t,.10,.39)
        # Upper-register lead phrases appear in the second half of the loop.
        if bridge or bar%8==7:
            for i in range(4):
                m=root+melody[(bar*2+i)%len(melody)]
                mix(note("lead",m,int(beat*.76*RATE)),t+i*beat,.095,.14)
    # Soft limiter, with a small loop-boundary crossfade to eliminate click.
    pcm=array("h")
    nfade=300
    for i in range(frames):
        if i<nfade or i>=frames-nfade:
            gain=min(1,i/nfade,(frames-1-i)/nfade)
        else:gain=1
        pcm.append(int(math.tanh(left[i]*1.22)*gain*30000))
        pcm.append(int(math.tanh(right[i]*1.22)*gain*30000))
    if __import__("sys").byteorder!="little":pcm.byteswap()
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(output),"wb") as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(pcm.tobytes())
    return frames/RATE

def generate(output):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    for name in TRACKS:
        seconds=render(name,output/f"{name}.wav")
        print(f"{name}: {seconds:.1f} s")

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--output",default="assets/music")
    args=parser.parse_args();generate(args.output)
