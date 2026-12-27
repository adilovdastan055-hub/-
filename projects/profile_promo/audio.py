"""Звук: <ref.mp4> <own.wav> <outDir> -> track_ref.wav (музыка референса + SFX) и track_own.wav (своя музыка + SFX)"""
import sys,subprocess,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'));sys.path.insert(0,'.')
from vedit.sfx import sfx_path,PEAK
ref,own,out=sys.argv[1:4]
E=[('whoosh',14,.5),('swoosh',36,.4),('swoosh',53,.5),('whoosh',65,.7),('whoosh',79,.8),('whoosh',100,.8),('whoosh',117,.8),('pop',122,.4),('pop',129,.7),('impact',153,.8),('swoosh',166,.5),('whoosh',207,.7),('impact',217,.8),
('click',219,.5),('swoosh',232,.6),('pop',241,.6),('swoosh',249,.4),('whoosh',265,.8),('whoosh',278,.8),('click',285,.4),('swoosh',291,.6),('impact',302,1),('pop',314,.6),('click',322,.6),('click',354,.6),('impact',363,.9),('whoosh',377,.7),
('click',383,.5),('click',388,.5),('ding',394,.25),('ding',395.5,.2),('impact',397,.7),('whoosh',414,.8),('impact',416,1)]
def mix(music,mv,sv,dst):
    a=['ffmpeg','-v','error','-y','-i',music];F=[f'[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={mv},apad,atrim=0:15,afade=t=out:st=14.2:d=0.8[m]'];n=['[m]']
    for i,(k,f,v) in enumerate(E):
        a+=['-i',str(sfx_path(k))];d=max(0,round((f/30-PEAK[k])*1000));F.append(f'[{i+1}:a]aformat=channel_layouts=stereo,volume={v*sv},adelay={d}|{d}[s{i}]');n.append(f'[s{i}]')
    F.append(''.join(n)+f'amix=inputs={len(n)}:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,atrim=0:15[o]')
    subprocess.run(a+['-filter_complex',';'.join(F),'-map','[o]',dst],check=True)
mix(ref,1,.3,f'{out}/track_ref.wav');mix(own,.55,.6,f'{out}/track_own.wav')
