"""Make the list of clips to record: tools/work/jobs_all.json (clip path -> [voice, text]).

Usage (from the repo root):  node tools/extract_inline.js && python3 tools/plan.py
Voice: F = woman (first speaker), M = man. Speaker names below decide who is who.
"""
import json,os,re,sys
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
SRC=os.path.join(ROOT,'content'); WORK=os.path.join(HERE,'work')
M=set("Ben Tom Ton Kai Dad Win Sam Arm Ken Jay Por Lukas Kong Max Leo Jack Dan Golf Hans Grandpa Oat Ohm Pond Jin Joe Lucas Pete Tan Tor Bas Gun Tim Art Earth Uncle Brother Boy Boyfriend Man Ahmad Kla Tum Bank Pao Kao Nut Toon Mo Lek Sun Ming Ning Tee".split())
F=set("Mai Ploy Mint Mook Fern Mum Lisa Nok Fah Nam Fon Bee Ann Lin Pim Emma Jane Bow Mew Nan Gift Mild Aom Beam May Toey Earn Lena Praew Grandma Claire Yuki Woman Sister Aunt Mom Mother Ella Ying June Pear Sophie Sara Joy Kwan Nun Ice Prae Kaew Noon Fai Bam Jai Nong Aiko Host mother".split())
def g(n):
  if n.startswith(('Mr.','Mr ')): return 'M'
  if n.startswith(('Ms.','Mrs.',"Fern's mum",'Host mother','Nong Fai')): return 'F'
  return 'M' if n in M else 'F' if n in F else None
def slug(t): return re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-')[:60]
jobs={}  # path -> (voice,text)
INL={d['lv']:d['topics'] for d in json.load(open(os.path.join(WORK,'inline.json')))}
for lv in range(1,8):
  for cv in json.load(open(f'{SRC}/m{lv}.json'))+INL.get(lv,[]):
    sp=[]
    for l in cv['lines']:
      if l[0] not in sp: sp.append(l[0])
    v={}
    for k,s in enumerate(sp):
      x=g(s)
      if x is None:
        others=[v[o] for o in v]
        x=('M' if others[-1]=='F' else 'F') if others else ('F' if k%2==0 else 'M')
      v[s]=x
    # if first two speakers unknown-ish fine
    for i,l in enumerate(cv['lines']): jobs[f"m{lv}/{cv['id']}-l{i}.mp3"]=(v[l[0]],l[1])
    q=v[sp[0]]; a='M' if q=='F' else 'F'
    for i,t in enumerate(cv.get('talk',[])):
      jobs[f"m{lv}/{cv['id']}-q{i}.mp3"]=(q,t[0]); jobs[f"m{lv}/{cv['id']}-a{i}.mp3"]=(a,t[2])
    for w in cv.get('words',[]): jobs[f"w/{slug(w[0])}.mp3"]=('F',w[0])
json.dump(jobs,open(os.path.join(WORK,'jobs_all.json'),'w'))
print(len(jobs), sum(len(t) for _,t in jobs.values()))
