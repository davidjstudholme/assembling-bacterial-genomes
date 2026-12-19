#!/usr/bin/env python3
"""Conservative offline cleanup of Hybracter 0.12.0 complete-genome ALE SAMs.
Dry run by default. Stop Hybracter and all its workers before applying.
Linux only; requires pgrep and lsof for deletion. Python 3.9+.
"""
import argparse
import datetime
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

STAGES = {'chrom_pre_polish_1': 'chrom_pre_polish', **{s:s for s in ('medaka_rd_1','medaka_rd_2','polypolish','pypolca')}}

def fingerprint(p):
    s = p.stat()
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)

def candidate(root, sam):
    sample, sep, stage = sam.stem.partition('_')
    if not sep or stage not in STAGES:
        return None
    stage = STAGES[stage]
    score = root / 'ale_scores_complete' / sample / (stage + '.score')
    ale = root / 'ale_out_files' / sample / (stage + '.ale')
    paths = (sam, score, ale)
    try:
        if any(p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to(root) for p in paths):
            return None
        before = tuple(fingerprint(p) for p in paths)
        if any(s[2] == 0 for s in before) or before[1][3] < before[0][3]:
            return None
        value = float(score.read_text().strip())
        if not math.isfinite(value):
            return None
        # ALE score is normally in the header; do not read multi-GB reports in full.
        with ale.open() as f:
            match = next((re.match(r'^# ALE_score:\s*(\S+)', line) for _, line in zip(range(100), f) if line.startswith('# ALE_score:')), None)
        if not match or float(match.group(1)) != value:
            return None
        if before != tuple(fingerprint(p) for p in paths):
            return None
        return before
    except (OSError, ValueError):
        return None

def stopped():
    # Deliberately block even unrelated workflows owned by this user.
    r = subprocess.run(['pgrep','-u',str(os.getuid()),'-af',r'(^|[ /])(hybracter|snakemake)([ ]|$)'], capture_output=True,text=True)
    if r.returncode != 1:
        raise RuntimeError('Workflow process detected or pgrep failed:\n'+r.stdout+r.stderr)

def closed(path):
    r = subprocess.run(['lsof','-t','--',str(path)],capture_output=True,text=True)
    return r.returncode == 1 and not r.stdout.strip() and not r.stderr.strip()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path,help='Hybracter output directory, e.g. hybracter-hybrid')
    p.add_argument('--apply',action='store_true',help='Actually delete verified SAM files')
    args=p.parse_args()
    out=args.output.resolve(); root=(out/'processing').resolve(); sams=root/'ale_sams'
    if not sams.is_dir() or not (root/'ale_scores_complete').is_dir():
        p.error('Expected Hybracter complete-genome ALE directories not found')
    if args.apply:
        for tool in ('pgrep','lsof'):
            if not shutil.which(tool): p.error(f'{tool} is required for --apply')
        stopped()
    items=[]
    for sam in sorted(sams.glob('*.sam')):
        fp=candidate(root,sam)
        if fp:
            items.append((sam,fp)); print(f'{fp[0][2]/2**30:8.2f} GiB  {sam.name}')
    print(f'{len(items)} candidates; {sum(fp[0][2] for _,fp in items)/2**30:.2f} GiB apparent size')
    if not args.apply or not items:
        print('No files deleted.'); return
    print('Stop all Hybracter/Snakemake workers and prevent any restart during cleanup.')
    if input('Type DELETE to proceed: ') != 'DELETE':
        print('Cancelled.'); return
    stopped()
    log=out/('ale_cleanup_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.jsonl')
    count=total=0
    with log.open('x') as f:
        def record(event, sam, size):
            f.write(json.dumps({'time':datetime.datetime.now(datetime.timezone.utc).isoformat(),'event':event,'path':str(sam),'bytes':size})+'\n'); f.flush(); os.fsync(f.fileno())
        for sam,fp in items:
            stopped()
            if candidate(root,sam)!=fp or not closed(sam) or candidate(root,sam)!=fp:
                print('Skipping changed/open/unverified:',sam.name); continue
            record('intent',sam,fp[0][2]); sam.unlink(); record('deleted',sam,fp[0][2]); count+=1; total+=fp[0][2]
    print(f'Deleted {count} SAMs ({total/2**30:.2f} GiB apparent size). Log: {log}')
    print('Run a Snakemake dry-run before restarting; verify actual free space with df -h.')

if __name__=='__main__':
    try: main()
    except (RuntimeError,OSError,EOFError,KeyboardInterrupt) as e:
        sys.exit(f'Stopped: {e}')
