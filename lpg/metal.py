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

# Original fighter songs: explicit riff rhythms, chord progressions and motifs.
# None contains external recordings or melodies. The keys match FighterSpec.key.
# (title, genre, bpm, MIDI root, verse groove, chorus groove, chord roots, lead motif)
CHARACTER_THEMES = {
    "volt": ("Sobrecarga", "Speed metal", 184, 40,
             (0,0,3,0,5,0,7,3,0,0,10,0,7,5,3,2),
             (0,3,None,5,7,None,5,3,0,3,None,10,7,5,3,None),
             (0,0,3,5,0,7,5,3), (12,15,17,19,22,19,17,15)),
    "iron": ("El corazón del yunque", "Groove metal", 112, 35,
             (0,None,0,0,3,None,1,None,0,0,None,6,None,5,3,None),
             (0,None,None,0,6,None,5,None,3,None,3,1,0,None,0,None),
             (0,0,1,0,3,0,6,5), (12,None,10,6,7,None,3,1)),
    "shade": ("Réquiem sin luna", "Doom / gothic metal", 130, 38,
              (0,None,1,None,0,0,None,6,0,None,3,None,1,None,0,None),
              (0,None,3,None,1,None,0,None,6,None,5,None,3,None,1,None),
              (0,1,0,6,3,1,5,0), (12,13,15,None,18,17,13,12)),
    "prism": ("La última aurora", "Power metal", 158, 45,
              (0,0,7,0,4,0,7,0,0,0,9,0,7,4,2,0),
              (0,None,4,None,7,7,9,None,0,4,7,None,12,None,9,7),
              (0,5,9,7,0,4,5,7), (12,16,19,21,19,16,14,16)),
}

def theme_title(key):
    return CHARACTER_THEMES[key][0] if key in CHARACTER_THEMES else ""

def render_character(name, output, bars=24):
    title, genre, bpm, root, verse, chorus, chords, motif=CHARACTER_THEMES[name]
    beat=60/bpm
    frames=round(RATE*beat*4*bars)
    stereo=[array("f",[0])*frames,array("f",[0])*frames]
    # Deliberate variations: intro, two riff sections, solo and final chorus.
    def mix(sample, start, vol, pan=0):
        pos=round(start*RATE)
        for i,value in enumerate(sample):
            j=pos+i
            if j>=frames: break
            stereo[0][j]+=value*vol*(1-pan*.70)
            stereo[1][j]+=value*vol*(1+pan*.70)
    for bar in range(bars):
        t=bar*4*beat
        section=bar%24
        chorus_section=8<=section<12 or section>=20
        solo=16<=section<20
        intro=section<4
        chord=chords[bar%len(chords)]
        groove=chorus if chorus_section else verse
        if intro:
            groove=tuple(x if i%2==0 else None for i,x in enumerate(groove))
        for step,offset in enumerate(groove):
            if offset is None: continue
            start=t+step*beat/4
            muted=not chorus_section and not intro and (step%4!=0 or name=="volt")
            duration=beat*(.20 if muted else .44 if step+1<len(groove) and groove[step+1] is None else .24)
            midi=root+chord+offset
            for detune,pan,delay in [(-8,-.68,0),(9,.68,.009)]:
                mix(note("guitar",midi,int(duration*RATE),muted,detune),start+delay,.18,pan)
            mix(note("bass",midi-12,int(duration*RATE),muted),start,.135)
        # Drummer's timing is specific to the character, not a shared loop.
        for step in range(16):
            pos=t+step*beat/4
            if name=="volt":
                kick=step%2==0 or (not intro and step in (7,11,15))
                snare=step in (4,12)
                hat=step%2==0
            elif name=="iron":
                kick=step in (0,3,6,8,10,14)
                snare=step in (4,12) if chorus_section else step==8
                hat=step%4==0 or step==14
            elif name=="shade":
                kick=step in (0,6,8,11,14)
                snare=step in (4,12)
                hat=step%4==0 or step in (10,14)
            else:
                kick=step%2==0 or (chorus_section and step%4==3)
                snare=step in (4,12)
                hat=step%2==0
            if kick:mix(drum("kick"),pos,.235)
            if snare:mix(drum("snare"),pos,.20,-.10)
            if hat:mix(drum("open" if step in (6,14) else "hat"),pos,.063,.32 if step%4 else -.24)
            if bar%4==3 and step>=13:mix(drum("tom"),pos,.135,(-1)**step*.33)
        if bar%4==0:mix(drum("crash"),t,.12,.4)
        # Individual motifs are heard in the intro, chorus and solo.
        if intro or chorus_section or solo:
            notes_per=8 if solo and name in ("volt","prism") else 4 if name!="shade" else 2
            for i in range(notes_per):
                n=motif[(bar*notes_per+i)%len(motif)]
                if n is None:continue
                dur=beat*4/notes_per
                start=t+i*dur
                pitch=root+chord+n
                # Nox has spacious octave harmony; Iria uses bright parallel thirds.
                mix(note("lead",pitch,int(dur*.90*RATE)),start,.105,.18)
                if name=="shade":
                    mix(note("lead",pitch-12,int(dur*.95*RATE),False,-5),start+.018,.046,-.45)
                if name=="prism" and chorus_section:
                    mix(note("lead",pitch+4,int(dur*.85*RATE),False,4),start+.008,.043,-.38)
    return save_stereo(output,stereo[0],stereo[1],frames)


def save_stereo(output,left,right,frames):
    pcm=array("h")
    nfade=min(350,frames//2)
    for i in range(frames):
        gain=min(1,i/max(1,nfade),(frames-1-i)/max(1,nfade))
        pcm.append(int(math.tanh(left[i]*1.18)*gain*30000))
        pcm.append(int(math.tanh(right[i]*1.18)*gain*30000))
    if __import__("sys").byteorder!="little":pcm.byteswap()
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(output),"wb") as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(pcm.tobytes())
    return frames/RATE


def render(name, output, bars=None):
    if name in CHARACTER_THEMES:
        return render_character(name,output,24 if bars is None else bars)
    bars=16 if bars is None else bars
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
    for name in (*TRACKS,*CHARACTER_THEMES):
        seconds=render(name,output/f"{name}.wav")
        print(f"{name}: {seconds:.1f} s")

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--output",default="assets/music")
    args=parser.parse_args();generate(args.output)

