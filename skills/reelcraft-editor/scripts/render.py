"""Local renderer adapted from the creator-supplied Resellmandu Reel skill.
Original timing and visual recipes retained; procedural sound bank replaces the embedded samples.
"""
import argparse, json, math, os, re, shutil, subprocess as sp
from cues import validate_cues
from sfx import make_wavelet, CLIPS
import tempfile, wave
from functools import lru_cache
from fractions import Fraction
from pathlib import Path
import numpy as np
from PIL import Image as I, ImageDraw, ImageFont, ImageFilter, features

cli = argparse.ArgumentParser()
for arg in ('source','cues','output'):
    cli.add_argument(arg,type=Path)
for flag in ('preview','steady','dry','fit'):
    cli.add_argument('--'+flag,action='store_true')
cli.add_argument('--fx-db',type=float,default=0)
cli.add_argument('--voice-db',type=float,default=None)
opt = cli.parse_args()
if not math.isfinite(opt.fx_db) or not -60 <= opt.fx_db <= 6 or (opt.voice_db is not None and (not math.isfinite(opt.voice_db) or not -30 <= opt.voice_db <= 12)):
    cli.error('Gain outside supported range')
src = str(opt.source.resolve(strict=True))
dst = str(opt.output.resolve())
if Path(dst).exists(): raise FileExistsError('Choose a new output name')
if Path(dst).suffix.lower() != '.mp4': raise ValueError('Output must be .mp4')
Path(dst).parent.mkdir(parents=True,exist_ok=True)
info = json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_format',src]))
v = next(k for k in info['streams'] if k['codec_type']=='video' and not k.get('disposition',{}).get('attached_pic'))
audio = next((k for k in info['streams'] if k['codec_type']=='audio'),None)
duration = float(v.get('duration') or info['format']['duration'])
rate = v.get('avg_frame_rate','0/0')
if rate in ('0/0','0/1'): rate = v.get('r_frame_rate','30')
fps = Fraction(15) if opt.preview else min(Fraction(60),Fraction(rate))
if not 0 < fps <= 60 or not math.isfinite(duration) or not 0 < duration: raise ValueError('Check media timestamps')
W,H = (360,640) if opt.preview else (1080,1920)
rows = validate_cues(json.loads(opt.cues.read_text(encoding='utf8')), duration)
FF = ['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1']
def make_fx(path):
    mix = np.zeros(round(duration*48000),dtype=np.float32)
    def add(t,name,db=-16):
        n,p = CLIPS[name]
        wavelet = make_wavelet(name).copy()
        wavelet *= 10**((db+opt.fx_db)/20)/max(.001,abs(wavelet).max())
        i = round(t*48000)-p
        lo,hi = max(0,i),min(len(mix),i+n)
        if hi>lo: mix[lo:hi] += wavelet[lo-i:hi-i]
    for a,b,k,A,B,C,h,dy in rows:
        s = a+.10
        if k=='play': add(s,'tap',-11); add(h,'pop')
        if k=='interrupt': add(h,'glitch',-14)
        if k=='lock': add(s,'whoosh'); add(a+.46,'ping'); add(h,'tap',-11)
        if k=='card': add(s,'whoosh',-14); add(h,'tone')
        if k=='title': add(h,'shine',-18)
        if k=='underline': add(s,'air',-12); add(h,'pop')
        if k=='offer':
            for i in range(3): add(s+i*.09,'tick',-20)
            add(h,'air',-11); add(h+.05,'pop2')
        if k=='choices': add(s,'pop',-14); add(h,'pop2',-14)
        if k=='check': add(h,'ring',-16)
        if k=='timer':
            add(s,'whoosh')
            for i in range(3):
                if h+.5*i<b: add(h+.5*i,'tick',-15)
        if k=='cta': add(a+.32,'pop'); add(h,'tap',-11); add(h+.10,'ping',-16)
    n = min(1200,len(mix)//2)
    mix[:n] *= np.linspace(0,1,n); mix[-n:] *= np.linspace(1,0,n)
    with wave.open(str(path),'wb') as f:
        f.setparams((1,2,48000,0,'NONE',''))
        f.writeframes((np.clip(mix,-.97,.97)*32767).astype('<i2').tobytes())

white,gold,red,mint,ink = '#FFFFFF','#FFE161','#FF2444','#6FF5B3','#10111A'
def findfont(var,families,default):
    if os.getenv(var): return os.environ[var]
    if shutil.which('fc-match'):
        for fam in families:
            p = sp.check_output(['fc-match','-f','%{file}',fam+':style=Bold'],text=True)
            if p and fam.replace(' ','').lower() in Path(p).name.replace(' ','').lower(): return p
    return default
latin = findfont('LATIN_FONT',['Inter','DejaVu Sans'],'DejaVuSans-Bold.ttf')
dev = findfont('DEV_FONT',['Mukta','Noto Sans Devanagari','Hind'],'NotoSansDevanagari-Bold.ttf')
def devtext(s): return bool(re.search(r'[\u0900-\u097f]',s))
if any(devtext(w) for row in rows for w in row[3:6]) and not features.check('raqm'):
    raise RuntimeError('Use a build of Pillow with RAQM or a native text shaper')
def blank(w,h): return I.new('RGBA',(w,h))
@lru_cache(180)
def lettering(text,size,color,width):
    runs = re.findall(r'[\u0900-\u097f\u200c\u200d]+|[^\u0900-\u097f\u200c\u200d]+',text)
    fonts = [ImageFont.truetype(dev if devtext(z) else latin, size if devtext(z) else round(.91*size)) for z in runs]
    lengths = [f.getlength(z) for z,f in zip(runs,fonts)]
    im = blank(math.ceil(sum(lengths))+size,3*size); d = ImageDraw.Draw(im); x = size//2
    for z,font,dx in zip(runs,fonts,lengths):
        d.text((x,round(1.7*size)),z,font=font,fill=color,anchor='ls')
        x += dx
    box = im.getbbox()
    if box is None: return blank(1,1)
    im = im.crop(box)
    if im.width>width: im = im.resize((width,max(1,round(width*im.height/im.width))),I.Resampling.LANCZOS)
    return im
def over(bg,im,x,y):
    bg.alpha_composite(im,(round(x-im.width/2),round(y-im.height/2)))
def word(bg,txt,x,y,size,color=white,w=840):
    if txt.strip(): over(bg,lettering(txt,size,color,w),x,y)
def unit(u): return max(0,min(1,u))
def ease(u): return 1-(1-unit(u))**4
def spring(u):
    z=unit(u)-1
    return 1+2.6*z**3+1.6*z*z
def graphic(t,row):
    a,b,k,A,B,C,h,dy = row
    age=t-a
    layer=blank(1080,1000)
    finish = 1 if b>=duration-.04 else unit((b-t)/.13)
    def place(im,x,y,when,scale=.82,angle=0,alpha=1):
        dt=t-when
        if dt<0: return
        q=ease(dt/.33); r=scale+(1-scale)*spring(dt/.36)
        if abs(r-1)>.001: im=im.resize((round(im.width*r),round(im.height*r)),I.Resampling.BILINEAR)
        if angle: im=im.rotate(angle,I.Resampling.BICUBIC,expand=True)
        opacity=unit(dt/.09)*finish*unit(alpha)
        if opacity<1:
            im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:round(v*opacity)))
        over(layer,im,x,y-780+dy+76*(1-q)-36*(1-finish))
    def line(txt,y,when,size=115,color=white,w=840,alpha=1):
        if txt.strip():
            place(lettering(txt,size,color,w),540,y,when,alpha=alpha)
    def product(text,y,start):
        line(text,y,start,94)
    def stroke(y,start):
        q=ease((t-start)/.34)
        if q<=0:return
        im=blank(580,44)
        ImageDraw.Draw(im).line([(i,round(29-15*math.sin(i/210))) for i in range(0,int(570*q)+1,3)],red,11)
        place(im,540,y,start,1)
    if k in ('play','interrupt'):
        im=blank(850,172); d=ImageDraw.Draw(im)
        logo=lettering(A,124,white,604)
        left=(850-190-logo.width)//2
        d.rounded_rectangle((left,28,left+164,144),32,red)
        d.polygon([(left+66,58),(left+66,114),(left+114,86)],white)
        over(im,logo,left+190+logo.width/2,86)
        place(im,540,1120,a-.13 if a==0 else a)
        line(B,1320,h,122,white if k=='play' else gold)
        bar=blank(770,36); d=ImageDraw.Draw(bar)
        color=red if k=='play' else gold
        x=round(16+727*(.09+(.8 if k=='play' else .32)*age/(b-a)))
        d.rounded_rectangle((14,12,752,24),6,'#82828D')
        d.rounded_rectangle((14,12,x,24),6,color); d.ellipse((x-14,4,x+14,32),color)
        place(bar,540,1440,a-.13,1)
    if k=='lock':
        im=blank(748,208); d=ImageDraw.Draw(im)
        d.rounded_rectangle((4,4,744,204),48,'#20212C','#8F9099',3)
        d.rounded_rectangle((30,29,180,179),34,red)
        y=round(44+24*spring((age-.30)/.24))
        d.arc((76,y,134,y+66),180,360,white,10)
        for x in (81,129): d.line((x,y+31,x,y+45),white,10)
        d.rounded_rectangle((65,99,145,154),12,white); d.ellipse((98,113,112,129),red)
        for i in range(30):
            z=round(4+47*abs(math.sin(i*.45+8*t)*math.cos(i*1.5-5*t))*(1-ease((t-h)/.15)))
            x=235+i*12
            d.rounded_rectangle((x,104-z,x+7,104+z),3,gold if i<20 else white)
        if t<h: d.polygon([(636,74),(636,134),(685,104)],white)
        else:
            for x in (634,666): d.rounded_rectangle((x,74,x+17,134),5,gold)
        place(im,540,1145,a,.7,6*(1-ease(age/.3)))
        if t<h: line(A,1372,a+.08,121,alpha=unit((h-t)/.12))
        else: line(B,1372,h,130,gold)
    if k=='card':
        im=blank(510,302); d=ImageDraw.Draw(im)
        d.rounded_rectangle((2,2,507,299),34,'#22232B','#9899A1',3)
        for i in range(7): d.arc((255+i*16,73+i*15,686,460),179,280,'#454452',2)
        d.rounded_rectangle((47,71,144,143),12,'#F9D580')
        for y in (95,119): d.line((48,y,141,y),'#B78D3C',3)
        for j in range(16):
            x=53+20*j+27*(j//4); d.ellipse((x,218,x+12,230),white)
        word(im,A,391,109,147,white,148)
        q=ease(age/.36); im=im.resize((round(60+450*q),302))
        place(im,540,1153,a,.68,7+28*(1-q))
        badge=blank(146,146); d=ImageDraw.Draw(badge)
        d.ellipse((2,2,144,144),red,ink,7)
        for i in (-1,1): d.line((48,73-25*i,98,73+25*i),white,13)
        place(badge,761,1251,h,.34)
        line(B,1430,a+.15,113,gold)
    if k in ('title','underline','offer'):
        line(A,1080 if k=='offer' else 1136,a,85 if k=='offer' else 114)
        line(B,1270 if k=='offer' else 1320,h,152,gold)
        if k=='offer':
            stroke(1153,a+.11); product(C,1466,min(h+.46,b-.47))
        if k=='underline': stroke(1440,h+.12)
    if k=='choices':
        for j,(label,when) in enumerate(((A,a),(B,h))):
            im=blank(392,166); d=ImageDraw.Draw(im)
            d.rounded_rectangle((2,2,389,163),40,white,'#CED2DF',3)
            word(im,label,196,83,85,'#217830' if j==0 else '#562783',326)
            glow=blank(392,166); gx=round(-90+620*unit((t-when-.2)/.6))
            ImageDraw.Draw(glow).polygon([(gx,2),(gx+43,2),(gx-28,164),(gx-76,164)],(255,255,255,90))
            im.alpha_composite(glow)
            place(im,322+436*j,1184,when,.56,(j*2-1)*11*(1-ease((t-when)/.32)))
        line(C,1390,h+.16,114,gold)
    if k=='check':
        im=blank(850,158); d=ImageDraw.Draw(im)
        title=lettering(A,122,mint,655); x=(850-title.width-157)//2
        d.ellipse((x,19,x+120,139),mint)
        q=unit((t-h)/.09); z=unit((t-h-.09)/.12)
        if q: d.line((x+29,79,x+29+22*q,79+22*q),ink,13)
        if z: d.line((x+51,101,x+51+42*z,101-46*z),ink,13)
        over(im,title,x+157+title.width/2,79)
        place(im,540,1196,a,.7); line(B,1397,h+.04,119)
    if k=='timer':
        im=blank(158,196); d=ImageDraw.Draw(im)
        d.line([(22,17),(36,67),(122,129),(136,179)],white,8)
        d.line([(136,17),(122,67),(36,129),(22,179)],white,8)
        for y in [17,179]: d.line((6,y,151,y),gold,13)
        u=unit(age/(b-a))
        d.polygon([(41+20*u,43+30*u),(117-20*u,43+30*u),(79,95)],gold)
        d.polygon([(36,165),(122,165),(79,160-40*u)],gold); d.line((79,94,79,158),gold,4)
        place(im,232,1196,a,.8,180*ease(age/.56)-7)
        place(lettering(A,115,gold,599),640,1195,a+.07)
        line(B,1404,h+.13,106)
    if k=='cta':
        line(A,1086,a,108,gold)
        start=min(a+.29,max(a,h-.37))
        im=blank(810,202); d=ImageDraw.Draw(im)
        d.rounded_rectangle((1,9,808,200),95,'#9F001A')
        d.rounded_rectangle((1,1,808,188),94,red,'#FFA5A5',3)
        d.polygon([(54,93),(164,49),(131,145),(105,115),(80,133),(81,104)],white)
        d.polygon([(81,104),(145,68),(104,115),(80,133)],'#FFBFC6')
        word(im,B,465,94,88,white,555)
        hit=unit((t-h+.1)/.1)-unit((t-h)/.19)
        if hit: im=im.resize((round(810*(1-.066*hit)),round(202*(1-.066*hit))))
        place(im,540,1310,start,.55)
        line(C,1506,min(start+.62,b-.60),84)
        cursor=blank(260,265); d=ImageDraw.Draw(cursor)
        if 0<t-h<.39:
            r=round(102*ease((t-h)/.39))
            d.ellipse((109-r,109-r,109+r,109+r),(0,0,0,0),(255,255,255,round(255*(1-(t-h)/.39))),5)
        pts=[(109,109),(115,207),(139,186),(161,230),(185,218),(162,175),(203,173)]
        d.polygon(pts,white,ink,5)
        f=1-ease((t-h+.46)/.46)+.36*ease((t-h-.16)/.34)
        place(cursor,802+148*f,1369+130*f,h-.48,.91)
    shadow=I.new('RGBA',layer.size,(0,0,0,0))
    shadow.putalpha(layer.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v:v*.54))
    shadow.alpha_composite(layer,(0,-6))
    return shadow

def export(tmp):
    output=tmp/'render.mp4'
    size=f'{W}x{H}'
    mode='decrease' if opt.fit else 'increase'
    fit=f'pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x060712' if opt.fit else f'crop={W}:{H}'
    vf=f'fps={fps},scale={W}:{H}:force_original_aspect_ratio={mode}:force_divisible_by=2:out_range=pc,{fit},setsar=1,format=rgb24'
    inputs=FF+['-f','rawvideo','-s',size,'-r',str(fps),'-pix_fmt','rgb24','-i','pipe:0']
    chains=[]; parts=[]
    if audio:
        gain=opt.voice_db
        if gain is None:
            stats=sp.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-i',src,'-map','0:'+str(audio['index']),'-af','ebur128=framelog=verbose','-f','null','-'],capture_output=True,text=True,errors='replace')
            measured=re.findall(r'I:\s+(-?[0-9.]+) LUFS',stats.stderr)
            loud=float(measured[-1]) if measured else -15
            gain=max(-8,min(8,-15.2-loud)) if loud>-55 else 0
        offset=float(audio.get('start_time',0))-float(v.get('start_time',0))
        offset_filter=f'adelay={round(1000*offset)}:all=1' if offset>=0 else f'atrim=start={-offset}'
        inputs+=['-i',src]
        chains.append(f'[1:{audio["index"]}]aresample=48000,{offset_filter},asetpts=PTS-STARTPTS,volume={gain}dB,aformat=channel_layouts=stereo,apad,atrim=duration={duration}[voice]')
        parts.append('[voice]')
    if not opt.dry:
        effect=tmp/'fx.wav'; make_fx(effect)
        inputs+=['-i',str(effect)]
        chains.append(f'[{len(parts)+1}:a]aformat=channel_layouts=stereo[effects]')
        parts.append('[effects]')
    if parts:
        mix=''.join(parts)+f'amix=inputs={len(parts)}:normalize=0,alimiter=limit=0.825:level=0:latency=1[a]'
        inputs+=['-filter_complex',';'.join(chains+[mix]),'-map','0:v','-map','[a]','-c:a','aac','-b:a','224k','-ar','48000','-ac','2']
    inputs+=['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_trc','bt709','-colorspace','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast','-crf','20' if opt.preview else '16','-movflags','+faststart','-threads','2','-n',str(output)]
    fade=np.interp(np.arange(H)/H,[0,.406,.58,.79,1],[0,0,94,176,199]).astype('uint8')
    mask=I.fromarray(fade[:,None]).resize((W,H))
    dark=I.new('RGB',(W,H),'#060712')
    reader=sp.Popen(FF+['-i',src,'-map','0:'+str(v['index']),'-vf',vf,'-an','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
    writer=sp.Popen(inputs,stdin=sp.PIPE)
    frame=j=0
    try:
        while True:
            buf=reader.stdout.read(W*H*3)
            if not buf: break
            img=I.frombytes('RGB',(W,H),buf)
            t=frame/float(fps); frame+=1
            while j<len(rows) and t>=rows[j][1]: j+=1
            if j<len(rows) and rows[j][0]<=t:
                a,b=rows[j][:2]
                if not (opt.steady or opt.fit):
                    zoom=1+.036*math.sin(math.pi*(t-a)/(b-a))**2
                    dx=W*(1-1/zoom); dy=H*(1-1/zoom)
                    img=img.resize((W,H),I.Resampling.BILINEAR,box=(dx/2,dy*.32,W-dx/2,H-dy*.68))
                layer=graphic(t,rows[j])
                if opt.preview: layer=layer.resize((W,333),I.Resampling.LANCZOS)
                strength=min(1,(t-a)/.18 if j==0 and a>.01 or j and a-rows[j-1][1]>.015 else 1,
                             (b-t)/.18 if (j+1<len(rows) and rows[j+1][0]-b>.015) or (j==len(rows)-1 and b<duration-.02) else 1)
                img.paste(dark,(0,0),mask if strength>=1 else mask.point(lambda x:x*max(strength,0)))
                img.paste(layer,(0,round(H*780/1920)),layer)
            writer.stdin.write(img.tobytes())
    except BaseException:
        reader.kill(); writer.kill()
        reader.stdout.close()
        try: writer.stdin.close()
        except BrokenPipeError: pass
        reader.wait(); writer.wait()
        raise
    else:
        reader.stdout.close(); writer.stdin.close()
        rd=reader.wait(); wr=writer.wait()
    if rd or wr or abs(frame-float(fps)*duration)>1.1:
        raise RuntimeError('Check duration, timestamps and encoder output before delivery')
    # Atomic, non-overwriting publication on the destination filesystem.
    os.link(output,dst)
    print(frame,'frames at',fps,'fps')
with tempfile.TemporaryDirectory(prefix='.reelcraft-',dir=Path(dst).parent) as folder: export(Path(folder))

