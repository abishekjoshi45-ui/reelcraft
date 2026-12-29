#!/usr/bin/env python3
"""Verify MP4 dimensions, codec, timebase, audio and complete decode."""
import argparse,json,subprocess as sp
from fractions import Fraction

def check(path,expected_duration=None,preview=False,require_audio=True):
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)])); v=next(s for s in info['streams'] if s['codec_type']=='video'); a=next((s for s in info['streams'] if s['codec_type']=='audio'),None)
    fps=float(Fraction(v['avg_frame_rate'])); d=float(v.get('duration') or info['format']['duration']); errors=[]
    if (v['width'],v['height'])!=((360,640) if preview else (1080,1920)): errors.append('resolution')
    if v['codec_name']!='h264' or v['pix_fmt']!='yuv420p': errors.append('video format')
    if not 0<fps<=60: errors.append('fps')
    if expected_duration is not None and abs(d-expected_duration)>1/fps+.002: errors.append('duration')
    if require_audio and (not a or a['codec_name']!='aac' or a.get('sample_rate')!='48000' or a.get('channels')!=2): errors.append('audio format')
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',str(path),'-f','null','-'],check=True)
    result={'duration':d,'width':v['width'],'height':v['height'],'fps':fps,'video_codec':v['codec_name'],'audio_codec':a['codec_name'] if a else None,'errors':errors}
    print(json.dumps(result,indent=2)); return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('path'); p.add_argument('--duration',type=float); p.add_argument('--preview',action='store_true'); p.add_argument('--allow-silent',action='store_true'); a=p.parse_args(); raise SystemExit(bool(check(a.path,a.duration,a.preview,not a.allow_silent)['errors']))
