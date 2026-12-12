"""Record every clip in tools/work/jobs_all.json with Google Cloud Text-to-Speech into audio/.

Usage (from the repo root):
    export GOOGLE_TTS_API_KEY=your-own-key   # never commit this
    python3 tools/record.py                  # optional: W=4 parallel workers
Clips that already exist are skipped, so it is safe to stop and re-run.
LIMIT caps the characters sent in one run (Chirp 3 HD: 1M free per month).
"""
import json,os,base64,urllib.request,urllib.error,time,threading
from concurrent.futures import ThreadPoolExecutor
K=os.environ['GOOGLE_TTS_API_KEY']; HERE=os.path.dirname(os.path.abspath(__file__)); WORK=os.path.join(HERE,'work')
OUT=os.path.join(os.path.dirname(HERE),'audio'); LIMIT=int(os.environ.get('LIMIT','940000'))
VO={'F':'en-US-Chirp3-HD-Aoede','M':'en-US-Chirp3-HD-Charon'}
jobs=json.load(open(os.path.join(WORK,'jobs_all.json')))
used_f=os.path.join(WORK,'used.txt')
used=sum(len(t) for p,(g,t) in jobs.items() if os.path.exists(f'{OUT}/{p}'))
rl=[0]
lock=threading.Lock(); errs=[]
def one(item):
  global used
  p,(g,t)=item; fp=f'{OUT}/{p}'
  if os.path.exists(fp): return
  with lock:
    if used+len(t)>LIMIT: return
    used+=len(t); open(used_f,'w').write(str(used))
  body={"input":{"text":t},"voice":{"languageCode":"en-US","name":VO[g]},"audioConfig":{"audioEncoding":"MP3"}}
  for k in range(6):
    try:
      r=urllib.request.Request("https://texttospeech.googleapis.com/v1/text:synthesize",data=json.dumps(body).encode(),headers={"X-Goog-Api-Key":K,"Content-Type":"application/json"})
      d=json.load(urllib.request.urlopen(r,timeout=60)); break
    except urllib.error.HTTPError as e:
      msg=e.read().decode()[:200]
      if e.code in (429,500,503):
        rl[0]+=1; time.sleep(min(60,2**k*2)); continue
      with lock: used-=len(t)
      errs.append((p,e.code,msg)); return
    except Exception as e:
      time.sleep(2**k); continue
  else:
    with lock: used-=len(t)
    errs.append((p,'retry',''));return
  os.makedirs(os.path.dirname(fp),exist_ok=True)
  open(fp+'.tmp','wb').write(base64.b64decode(d["audioContent"])); os.replace(fp+'.tmp',fp)
items=list(jobs.items())
t0=time.time()
with ThreadPoolExecutor(int(os.environ.get('W','4'))) as ex:
  for i,_ in enumerate(ex.map(one,items)):
    if i%500==0: print(i,used,round(time.time()-t0),len(errs),rl[0],flush=True)
print('done used',used,'errs',len(errs)); print(errs[:10])
