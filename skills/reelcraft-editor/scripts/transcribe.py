#!/usr/bin/env python3
"""Optional local ASR with an already-installed faster-whisper model directory."""
import argparse,json
from pathlib import Path

def transcribe(audio,model_path,output,language=None):
    from faster_whisper import WhisperModel
    model_path=Path(model_path).resolve(strict=True); audio=Path(audio).resolve(strict=True); output=Path(output)
    if not model_path.is_dir(): raise ValueError('Pass a local model directory, not a remote model identifier')
    if output.exists(): raise FileExistsError(output)
    model=WhisperModel(str(model_path),device='cpu',compute_type='int8',local_files_only=True)
    segments,info=model.transcribe(str(audio),language=language,word_timestamps=True,vad_filter=False)
    result={'language':info.language,'segments':[{'start':s.start,'end':s.end,'text':s.text,'words':[{'start':w.start,'end':w.end,'word':w.word,'probability':w.probability} for w in (s.words or [])]} for s in segments]}
    with output.open('x',encoding='utf8') as f: json.dump(result,f,ensure_ascii=False,indent=2)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('audio'); p.add_argument('model_dir'); p.add_argument('output'); p.add_argument('--language',choices=['en','ne','hi']); a=p.parse_args(); transcribe(a.audio,a.model_dir,a.output,a.language)
