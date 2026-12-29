import json,os,sys,tempfile,unittest,subprocess as sp,shutil
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; SK=ROOT/'skills/reelcraft-editor'; SCRIPTS=SK/'scripts'; sys.path.insert(0,str(SCRIPTS)); sys.path.insert(0,str(ROOT/'scripts'))
from cues import validate_cues,KINDS
from sfx import CLIPS,make_wavelet
from install import install
from check_export import check
from inspect_video import inspect
class Cues(unittest.TestCase):
 def setUp(self): self.row=[0,2,'title','Start','Finish','',.5]
 def test_valid(self): self.assertEqual(validate_cues([self.row],2)[0][-1],0)
 def test_all_motifs(self): self.assertEqual({x[2] for x in validate_cues(json.loads((SK/'assets/example-cues.json').read_text()),22)},KINDS)
 def test_overlap(self):
  with self.assertRaises(ValueError): validate_cues([self.row,self.row],4)
 def test_invalid_beat(self):
  r=self.row.copy(); r[-1]=2
  with self.assertRaises(ValueError): validate_cues([r],2)
 def test_bad_text(self):
  r=self.row.copy(); r[3]=' '
  with self.assertRaises(ValueError): validate_cues([r],2)
 def test_nan(self):
  r=self.row.copy(); r[0]=float('nan')
  with self.assertRaises(ValueError): validate_cues([r],2)
 def test_unknown(self):
  r=self.row.copy(); r[2]='unknown'
  with self.assertRaises(ValueError): validate_cues([r],2)
 def test_shift(self):
  with self.assertRaises(ValueError): validate_cues([self.row+[999]],2)
 def test_empty(self):
  with self.assertRaises(ValueError): validate_cues([],2)
class Sound(unittest.TestCase):
 def test_all_effects(self):
  self.assertEqual(len(CLIPS),11)
  for name,(n,p) in CLIPS.items():
   y=make_wavelet(name); self.assertEqual(len(y),n); self.assertTrue(np.isfinite(y).all()); self.assertLessEqual(np.max(np.abs(y)),1.000001); self.assertEqual(float(y[0]),0); self.assertEqual(float(y[-1]),0)
 def test_deterministic(self):
  a=make_wavelet('air').copy(); make_wavelet.cache_clear(); self.assertTrue(np.array_equal(a,make_wavelet('air')))
class Install(unittest.TestCase):
 def test_install(self):
  with tempfile.TemporaryDirectory() as tmp:
   dest=Path(tmp)/'.agents/skills'; self.assertTrue((install(ROOT/'skills',dest,[])[0]/'scripts/render.py').exists())
   with self.assertRaises(FileExistsError): install(ROOT/'skills',dest,[])
@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg required')
class Media(unittest.TestCase):
 def test_preview_render(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp); raw=p/'raw.mp4'; out=p/'edited.mp4'; cue=p/'cues.json'
   sp.run(['ffmpeg','-v','error','-f','lavfi','-i','color=c=0x1b2430:s=180x320:r=15:d=2','-f','lavfi','-i','sine=frequency=220:duration=2','-c:v','libx264','-threads','1','-c:a','aac','-shortest',str(raw)],check=True)
   cue.write_text(json.dumps([[0,2,'underline','Local','Preview','',.5]]))
   sp.run([sys.executable,str(SCRIPTS/'render.py'),str(raw),str(cue),str(out),'--preview','--steady'],check=True)
   self.assertEqual(check(out,2,True)['errors'],[])
   r=sp.run([sys.executable,str(SCRIPTS/'render.py'),str(raw),str(cue),str(out),'--preview'],capture_output=True); self.assertNotEqual(r.returncode,0)
   self.assertTrue(inspect(raw,p/'inspection',2)['audio'])
if __name__=='__main__': unittest.main()
