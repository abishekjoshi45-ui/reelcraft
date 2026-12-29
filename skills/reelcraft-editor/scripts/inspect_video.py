#!/usr/bin/env python3
"""Probe source media, extract sampled frames and optionally a local audio track."""
import argparse,json,subprocess as sp
from pathlib import Path
from PIL import Image, ImageDraw

def inspect(source, output, samples=12):
    source=Path(source).resolve(strict=True); output=Path(output)
    if not 2<=samples<=48: raise ValueError('samples must be 2..48')
    output.mkdir(parents=True,exist_ok=False)
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(source)]))
    video=next(s for s in info['streams'] if s['codec_type']=='video' and not s.get('disposition',{}).get('attached_pic'))
    duration=float(video.get('duration') or info['format']['duration']); audio=next((s for s in info['streams'] if s['codec_type']=='audio'),None)
    times=[round(duration*(i+.5)/samples,3) for i in range(samples)]
    sheet=Image.new('RGB',(4*240,((samples+3)//4)*166),'#151820'); draw=ImageDraw.Draw(sheet)
    for i,t in enumerate(times):
        p=output/f'frame-{i:02d}.jpg'; sp.run(['ffmpeg','-nostdin','-v','error','-ss',str(t),'-i',str(source),'-map','0:'+str(video['index']),'-frames:v','1','-vf','scale=480:480:force_original_aspect_ratio=decrease','-q:v','3','-threads','1','-n',str(p)],check=True)
        im=Image.open(p).convert('RGB'); im.thumbnail((232,138)); x=(i%4)*240; y=(i//4)*166; sheet.paste(im,(x+(240-im.width)//2,y)); draw.text((x+8,y+141),f'{t:.3f}s',fill='white')
    sheet.save(output/'contact-sheet.jpg',quality=90)
    if audio: sp.run(['ffmpeg','-nostdin','-v','error','-i',str(source),'-map','0:'+str(audio['index']),'-vn','-ac','1','-ar','16000','-c:a','pcm_s16le','-n',str(output/'speech.wav')],check=True)
    # Do not write absolute input paths, arbitrary metadata or media tags.
    meta={'duration':duration,'width':video['width'],'height':video['height'],'fps':video.get('avg_frame_rate'),'video_codec':video.get('codec_name'),'audio':bool(audio),'sample_times':times,'notes':'Sampled frames are not exhaustive shot detection. Inspect shot changes and gestures in the actual recording.'}
    (output/'media.json').write_text(json.dumps(meta,indent=2)+'\n'); return meta
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('source'); p.add_argument('output'); p.add_argument('--samples',type=int,default=12); a=p.parse_args(); print(json.dumps(inspect(a.source,a.output,a.samples),indent=2))
