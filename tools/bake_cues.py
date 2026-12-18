"""Precompute the five short mono cues so mobile startup only loads resources."""
from pathlib import Path
import math, wave, struct
out=Path(__file__).resolve().parents[1]/'audio'
out.mkdir(exist_ok=True)
for key,f,length in [('step',74,.1),('bell',620,.46),('watch',134,.5),('punch',392,.23),('end',196,.9)]:
    with wave.open(str(out/(key+'.wav')),'wb') as w:
        w.setparams((1,2,22050,0,'NONE','not compressed'))
        pcm=bytearray()
        for i in range(int(22050*length)):
            t=i/22050
            s=math.sin(math.tau*f*t)+.24*math.sin(math.tau*f*2.01*t)
            pcm.extend(struct.pack('<h',int(8000*s*math.exp(-4*t/length)*min(1,t*100))))
        w.writeframes(pcm)
