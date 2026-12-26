"""Single-machine replication of the two local text studies on Apple silicon, no service.
Supply Jinja2 and NumPy in the active Python environment, plus Xcode command line tools.
"""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
from urllib.request import urlopen

here = Path(__file__).resolve().parent
repo = here.parents[1]
sys.path.insert(0,str(repo/'research'))
from specialty_items import load_items

llama='b13718'
headers={
'ggml-alloc.h':'d759012aa9a7ec0bc9b23a690d17bb42d56d839b2131d7ac3e65d45f764eac84',
'ggml-backend.h':'9c6ae50c00c698b4433166dc2e938863c84245a57ab2db4c99601466d8b80482',
'ggml-cpu.h':'316279e004cdeb8e6ef78599acb602bf79a8abdf897fed9fd1914808c1518c6e',
'ggml-opt.h':'3586de1bc8a934b5c72339e2b6937b0641e8f149b512231e666f67de0736eea2',
'ggml.h':'08e576b8622d7b44f1c790ff0b64caa986c557e977c350a9e9df999ecd1ac159',
'gguf.h':'108cb431b4e2c04e1ff1f1f21a8588a019da7d1f24ceca610d0d1ff0e24769fa',
'llama.h':'159cbe46419de02dfaafe02d65c22664a25dddfd3653148e7b9886b5ee70e457'}
models={
'nvidia':('nvidia/NVIDIA-Nemotron-3-Nano-4B-GGUF/resolve/ba223d14e45525f7fae81db77ea8cabeb2fc6c25/NVIDIA-Nemotron3-Nano-4B-Q4_K_M.gguf','be5d9a656a51922f24f1f09a759cebb694e1f5d9728bf0ef9f8c972c5a0b5ef2'),
'google':('google/gemma-4-E4B-it-qat-q4_0-gguf/resolve/4b4a2c1d584be7264f87aac328a1bc739ce81b6c/gemma-4-E4B_q4_0-it.gguf','676c35070db6dbe52f93e9c864ee0fba4eddea94b9c875d9cb10daff453fbaee')
}

def fetch(dest,url,digest):
    print('Verify' if dest.exists() else 'Fetch',dest.name,flush=True)
    h=hashlib.sha256()
    if dest.exists():
        with dest.open('rb') as fp:
            for block in iter(lambda:fp.read(2**20),b''):h.update(block)
        if h.hexdigest()!=digest:raise ValueError('Digest mismatch on disk: '+dest.name)
    else:
        part=dest.with_suffix(dest.suffix+'.part')
        with urlopen(url,timeout=180) as src,part.open('wb') as fp:
            for block in iter(lambda:src.read(2**20),b''):
                h.update(block)
                fp.write(block)
        if h.hexdigest()!=digest:raise ValueError('Download mismatch: '+dest.name)
        part.rename(dest)

def setup(work):
    if platform.system()!='Darwin' or platform.machine()!='arm64':raise RuntimeError('Apple silicon only')
    for h,digest in headers.items():
        sub='include/' if h=='llama.h' else 'ggml/include/'
        fetch(work/h,'https://raw.githubusercontent.com/ggml-org/llama.cpp/'+llama+'/'+sub+h,digest)
    name='llama-'+llama+'-bin-macos-arm64.tar.gz'
    fetch(work/name,'https://github.com/ggml-org/llama.cpp/releases/download/'+llama+'/'+name,
          '51e7cdb802fd2cf885bee0ef85ae0af97c4d39527b25d0cc19825ac86fbfd852')
    lib=work/('llama-'+llama)
    subprocess.run(['tar','xzf',name],cwd=work,check=True)
    subprocess.run(['clang++','-std=c++17','-O2','-I.',f'-L{lib}',f'-Wl,-rpath,{lib}',str(here/'score.cpp'),'-lllama','-o','score'],cwd=work,check=True)
    for publisher,(path,digest) in models.items():
        fetch(work/(publisher+'.gguf'),'https://huggingface.co/'+path,digest)
    rows=load_items('disjoint',work/'ss-specialty')+load_items('expert',work/'ss-specialty')
    if len(rows)!=232:raise ValueError('Unexpected cohort')
    (work/'machine.json').write_text(json.dumps(dict(platform=platform.system(),arch=platform.machine(),
        machine=subprocess.check_output(['sysctl','-n','hw.model'],text=True).strip(),release=platform.mac_ver()[0])))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('path',type=Path)
    p.add_argument('--prepare-only',action='store_true')
    p.add_argument('--later',action='store_true',help='Also evaluate the 23 FDA descriptions locally')
    args=p.parse_args()
    work=args.path.resolve()
    if work==repo or repo in work.parents:raise ValueError('Choose a scratch path outside the checkout')
    work.mkdir(mode=0o700,parents=True,exist_ok=True)
    setup(work)
    if not args.prepare_only:
        import local_eval
        from language_scores import aggregate
        import csv
        jobs=[('scene','question'),('alarms','question'),('scene','choices'),('other','question'),('other','choices')]
        if args.later:
            subprocess.run([sys.executable,'-B',str(here/'later.py'),str(work),'--prepare'],check=True)
            jobs.append(('later','question'))
        for phase,condition in jobs:
            for m in models:local_eval.run(work,m,phase,condition,None)
        scores=[r for r in aggregate(work,list(local_eval.names.values())) if r['input'] in ('question','choices')]
        with (work/'local-aggregates.csv').open('w') as f:
            w=csv.DictWriter(f,fieldnames=list(scores[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(scores)
