"""Validate the source-time cue contract before rendering."""
import math
KINDS = frozenset('play interrupt lock card title underline offer choices check timer cta'.split())
REQUIRED = {'play','interrupt','lock','card','title','underline','offer','choices','check','timer','cta'}

def number(x):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)

def validate_cues(rows, duration):
    if not number(duration) or duration <= 0: raise ValueError('Invalid source duration')
    if not isinstance(rows,list) or not rows: raise ValueError('Create a nonempty cue list first')
    result=[]; last=0.0
    for i,row in enumerate(rows):
        if not isinstance(row,list) or len(row) not in (7,8): raise ValueError(f'Cue {i}: expected seven or eight fields')
        a,b,kind,A,B,C,beat,*rest=row
        shift=rest[0] if rest else 0
        if not all(number(v) for v in (a,b,beat,shift)): raise ValueError(f'Cue {i}: invalid number')
        if not last<=a<=beat<b<=duration+.05 or b-a<.499: raise ValueError(f'Cue {i}: invalid or overlapping timing')
        if not isinstance(kind,str) or kind not in KINDS: raise ValueError(f'Cue {i}: unknown kind')
        if not all(isinstance(s,str) and len(s)<=180 and '\n' not in s and '\r' not in s for s in (A,B,C)): raise ValueError(f'Cue {i}: use short single-line text')
        if kind in REQUIRED and not (A.strip() and B.strip()): raise ValueError(f'Cue {i}: first and second text required')
        if kind=='offer' and not C.strip(): raise ValueError(f'Cue {i}: offer needs third text')
        if not -180<=shift<=180: raise ValueError(f'Cue {i}: shift exceeds supported range')
        # Reading-time suggestions live in visual-recipes.md; avoid rejecting a valid short utterance.
        result.append([a,b,kind,A,B,C,beat,shift]); last=b
    return result
