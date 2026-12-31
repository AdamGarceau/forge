"""50-thumbnail gate. Offline check that a video folder holds 50 or more distinct, reviewed
thumbnail candidates before anyone picks three finalists. It never approves a video.

Standalone: python3 forge_fifty.py <video-folder>   (exit 0 pass, 1 fail, 2 bad usage)
Needs Pillow (pip install pillow). Layout is in references/video-gates.md.
"""
from pathlib import Path
import hashlib,json,re,sys

def require(ok,reason):
    if not ok: raise ValueError(reason)

def check(root):
    from PIL import Image, ImageOps
    root=Path(root).resolve()
    directory=root/'THUMBS'/'candidates'
    receipt=directory/'review.json'
    require(receipt.resolve()==receipt and receipt.is_file() and receipt.stat().st_size<2500000,'missing or unsafe THUMBS/candidates/review.json')
    doc=json.loads(receipt.read_text())
    require(doc['video']==root.name,'wrong video folder')
    rows=doc['items']
    require(isinstance(rows,list) and 50<=len(rows)<=500,'need 50 or more candidates')
    seen=set(); signatures=[]
    for t in rows:
        name=t['file']
        require(re.fullmatch(r'[A-Za-z0-9_-]+\.(?:png|jpe?g|webp)',name) and Path(name).stem==t['id'],'unsafe filename or ID mismatch')
        path=directory/name
        require(not path.is_symlink() and path.is_file() and 2048<=path.stat().st_size<=20000000,'missing or empty render '+name)
        for key in ('premise','id','sha256','review'):
            v=' '.join(t[key].casefold().split())
            require((key,v) not in seen,'duplicate '+key)
            seen.add((key,v))
        require(hashlib.sha256(path.read_bytes()).hexdigest()==t['sha256'],'hash mismatch '+name)
        require(t['size']==120 and re.fullmatch(r'\d{4}-\d\d-\d\d',t['reviewed']) and t['reviewer'].strip(),'missing review')
        for key,limit in [('title',10),('review',22),('premise',15),('origin',3),('source',4)]:
            require(len(t[key].strip())>=limit and not re.search(r'\b(placeholder|todo|tbd|dummy|lorem ipsum)\b',t[key],re.I),'incomplete '+key)
        with Image.open(path) as im:
            w,h=im.size
            require(im.format in ['JPEG','PNG','WEBP'] and w>=480 and h>=270 and w*h<=25000000 and abs(w/h-16/9)<.04 and not getattr(im,'is_animated',False),'invalid image '+name)
            im.load()
            if 'A' in im.getbands() or 'transparency' in im.info:
                require(im.convert('RGBA').getchannel('A').getextrema()==(255,255),'transparent image')
            gray=ImageOps.grayscale(im)
            require(gray.resize((120,68)).entropy()>2.4,'blank or placeholder '+name)
            # Normalize luminance and contrast to catch recoloring and re-encoding.
            a=list(ImageOps.autocontrast(gray.resize((24,14))).tobytes())
            for b in signatures:
                require(sum(abs(i-j) for i,j in zip(a,b))>len(a)*7,'near duplicate '+name)
            signatures.append(a)
    return '%d reviewed files, video %s, receipt %s'%(len(rows),root.name,hashlib.sha256(receipt.read_bytes()).hexdigest())

def verify50(root):
    try:return True,check(root)
    except Exception as e:return False,'50-candidate check failed: '+str(e)


def main(argv=None):
    argv=sys.argv[1:] if argv is None else argv
    if len(argv)!=1:
        print(__doc__); return 2
    ok,detail=verify50(argv[0])
    print(('PASS: ' if ok else 'FAIL: ')+detail)
    return 0 if ok else 1

if __name__=='__main__':
    sys.exit(main())
