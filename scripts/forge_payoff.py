"""Viewer payoff gate. Local check that a video idea is backed by the source video, a separate
control video, real viewer comments, and three distinct promises with demonstrations. It blocks
when any input file changed after the review. It never approves a video.

Standalone: python3 forge_payoff.py <video-folder> [--project NAME] [--source URL] [--recorded LINE]
  --project  name the review must carry (default: the folder name)
  --source   if given, the reviewed source id must appear in this URL
  --recorded the "Viewer PAYOFF sha256 ..." line saved earlier; fails if the evidence changed since
Exit 0 pass, 1 fail, 2 bad usage. Layout is in references/video-gates.md.
"""
import datetime as dt
import json,hashlib,re,sys
from pathlib import Path

def require(value,why):
    if not value: raise ValueError(why)

def read(p,name):
    f=p/name
    require(f.resolve()==f and f.is_file() and 0<f.stat().st_size<=16000000,name+' absent, empty, oversized or redirected')
    return f.read_bytes()

def inputs(p):
    return {k:hashlib.sha256(read(p,k)).hexdigest() for k in
            ('BRIEF.md','source/SOURCE.json','beats/comments.json','bend/ANGLE.md','bend/DEMAND.md')}

def review(root,st=None):
    p=Path(root).resolve()
    st=st or {}
    raw=read(p,'bend/PAYOFF.json')
    d=json.loads(raw)
    require(d['decision']=='accepted' and d['project']==st.get('project',p.name),'held or wrong project')
    require(d['inputs']==inputs(p),'input changed since review')
    vid=json.loads(read(p,'source/SOURCE.json'))['video_id']
    require(re.fullmatch(r'[\w-]{11}',vid) and vid==d['source'] and vid in st.get('source',vid),'source mismatch')
    m=re.fullmatch(r'https://(?:youtu\.be/|(?:www\.)?youtube\.com/(?:watch\?v=|shorts/))([\w-]{11})',d['control'])
    require(m and m[1]!=vid,'need a different YouTube control')
    require(dt.date.fromisoformat(d['reviewed'])<=dt.date.today(),'future review')
    require(dt.date.fromisoformat(d['reviewed'])>=dt.date.fromisoformat(json.loads(read(p,'source/SOURCE.json'))['published']),'review predates source')
    def line(v):
        require(isinstance(v,str) and len(set(v.lower().split()))>=4 and not re.search(r'\b(tbd|todo|placeholder)\b',v,re.I),'incomplete evidence')
        return ' '.join(v.lower().split())
    keys='viewer question fit control_read objection before after failure'.split()
    require(len({line(d[k]) for k in keys})==len(keys),'repeated answers')
    comments=json.loads(read(p,'beats/comments.json'))
    require(isinstance(comments,list) and isinstance(d['asks'],list) and len(d['asks'])>=3,'need three comment links')
    seen=set();expectations=set();proofs=set()
    for a in d['asks']:
        i=a['index']
        require(type(i) is int and 0<=i<len(comments),'invalid comment index')
        text=comments[i]['text']
        require(isinstance(text,str) and text.strip(),'empty comment')
        seen.add(' '.join(text.lower().split()))
        expectations.add(line(a['expectation']))
        proofs.add(line(a['proof']))
    require(min(map(len,(seen,expectations,proofs)))>=3,'need three distinct asks and demonstrations')
    return 'Viewer PAYOFF sha256 '+hashlib.sha256(raw).hexdigest()


def main(argv=None):
    argv=list(sys.argv[1:] if argv is None else argv)
    opts={'--project':None,'--source':None,'--recorded':None}
    rest=[]
    while argv:
        a=argv.pop(0)
        if a in opts and argv: opts[a]=argv.pop(0)
        else: rest.append(a)
    if len(rest)!=1 or rest[0].startswith('-'):
        print(__doc__); return 2
    st={}
    if opts['--project']: st['project']=opts['--project']
    if opts['--source']: st['source']=opts['--source']
    try:
        line=review(rest[0],st)
        if opts['--recorded'] and opts['--recorded'].strip()!=line:
            raise ValueError('evidence changed since it was recorded')
    except (OSError,ValueError,TypeError,KeyError,IndexError,RecursionError) as exc:
        why=str(exc) if type(exc) is ValueError else 'missing or invalid evidence'
        print('FAIL: '+why); return 1
    print('PASS: '+line); return 0

if __name__=='__main__':
    sys.exit(main())
