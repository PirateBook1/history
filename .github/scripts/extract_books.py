#!/usr/bin/env python3
import os, re, sys, json, shutil, subprocess
from pathlib import Path
import pymupdf as fitz

MAX_BYTES = 95_000_000
repo = Path.cwd()
tmp = Path('/tmp/history_extract')
if tmp.exists():
    shutil.rmtree(tmp)
tmp.mkdir(parents=True)

def run_git(args, check=True):
    print('GIT', args, flush=True)
    r = subprocess.run(['git'] + args)
    if check and r.returncode != 0:
        raise SystemExit(f'git failed: {args}')
    return r.returncode

def split_pdf(src: Path, outdir: Path, stem: str):
    d = fitz.open(src)
    total = d.page_count
    meta = d.metadata
    d.close()
    if src.stat().st_size <= MAX_BYTES:
        out = outdir/src.name
        if out.exists():
            raise SystemExit(f'target exists: {out}')
        shutil.copy2(src, out)
        print('ADD', out.name, out.stat().st_size, flush=True)
        return [out]
    tmp_parts = []
    def rec(a, b, tag):
        p = outdir/f'__part_{tag}.pdf'
        sd = fitz.open(src); od = fitz.open()
        od.insert_pdf(sd, from_page=a, to_page=b); sd.close()
        if meta: od.set_metadata(meta)
        od.save(str(p), garbage=4, deflate=True, clean=True); od.close()
        sz = p.stat().st_size
        if sz > MAX_BYTES and a < b:
            p.unlink()
            mid = (a+b)//2
            rec(a, mid, tag+'a')
            rec(mid+1, b, tag+'b')
        else:
            tmp_parts.append((a,b,sz,p))
    rec(0, total-1, '0')
    outs = []
    for i,(a,b,sz,p) in enumerate(tmp_parts,1):
        name = f'{stem}（{i}）.pdf'
        dst = outdir/name
        if dst.exists():
            raise SystemExit(f'target exists: {dst}')
        os.replace(p, dst)
        outs.append(dst)
        print('ADD', name, sz, 'pages', b-a+1, flush=True)
    return outs

def push_with_retry():
    for attempt in range(1,4):
        rc = run_git(['-c','core.compression=0','-c','pack.compression=0','push','origin','HEAD:main'], check=False)
        if rc == 0:
            return
        print('push failed attempt', attempt, flush=True)
        import time; time.sleep(10)
    raise SystemExit('push failed after retries')

firsts = sorted(repo.glob('*.7z.001'))
print('groups:', len(firsts), flush=True)
if not firsts:
    raise SystemExit('no .7z.001 files found')

for first in firsts:
    base = first.name[:-4]
    parts = sorted(repo.glob(base + '.[0-9][0-9][0-9]'))
    if not parts:
        raise SystemExit(f'no parts for {base}')
    groupdir = tmp/base
    groupdir.mkdir(parents=True)
    print('=== EXTRACT', base, flush=True)
    r = subprocess.run(['7z','x','-y',f'-o{groupdir}',str(first)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-1500:]); print(r.stderr[-1500:], file=sys.stderr)
        raise SystemExit(f'7z failed for {base}: {r.returncode}')
    files = [p for p in groupdir.rglob('*') if p.is_file()]
    pdfs = [p for p in files if p.suffix.lower()=='.pdf']
    if not pdfs:
        raise SystemExit(f'no PDF in {base}: {[str(x) for x in files]}')
    new_files = []
    for pdf in pdfs:
        with open(pdf,'rb') as f:
            if f.read(5) != b'%PDF-':
                raise SystemExit(f'not PDF: {pdf}')
        new_files.extend(split_pdf(pdf, repo, pdf.stem))
    removed = []
    for p in parts:
        p.unlink()
        removed.append(p.name)
        print('REMOVE', p.name, flush=True)
    # Stage only this group's new files and removed part files.
    run_git(['add','--sparse','--'] + [p.name for p in new_files])
    for name in removed:
        run_git(['update-index','--force-remove','--',name])
    run_git(['status','--short'], check=False)
    run_git(['-c','user.name=github-actions[bot]',
             '-c','user.email=41898282+github-actions[bot]@users.noreply.github.com',
             'commit','-m',f'Convert split archive {base} to PDF books'])
    push_with_retry()
    print('PUSHED', base, flush=True)

print('ALL DONE', flush=True)
