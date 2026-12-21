#!/usr/bin/env python3
"""Read-only Hybracter chromosome polishing QC; Python standard library + minimap2 + Prodigal."""
import argparse,csv,hashlib,re,subprocess,statistics,sys
from pathlib import Path
P=argparse.ArgumentParser(description=__doc__); P.add_argument('run',type=Path); P.add_argument('--out',type=Path,required=True); P.add_argument('--threads',type=int,default=2); P.add_argument('--sample',action='append'); a=P.parse_args()
sup=a.run/'supplementary_results'; out=a.out; out.mkdir(parents=True,exist_ok=True)
stages=['medaka_rd_1','medaka_rd_2','polypolish','pypolca']; pairs=[(0,1),(1,2),(2,3),(1,3)]
def fasta(p):
    seqs=[]
    for l in p.read_text().splitlines():
        if l.startswith('>'): seqs.append('')
        elif l.strip(): seqs[-1]+=l.strip().upper()
    return seqs
def write(name,rows):
    if not rows: return
    with (out/name).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t'); w.writeheader(); w.writerows(rows)
def compare(old,new,x,y):
    if x==y: return dict(status='identical',substitutions=0,insertion_events=0,deletion_events=0,inserted_bp=0,deleted_bp=0,nontriplet_indels=0)
    p=subprocess.run(['minimap2','-x','asm5','--cs=long','-t',str(a.threads),str(old),str(new)],capture_output=True,text=True,check=True)
    hits=[l.split('\t') for l in p.stdout.splitlines() if 'tp:A:P' in l.split('\t')]
    r=dict(status='unresolved_alignment',substitutions=None,insertion_events=None,deletion_events=None,inserted_bp=None,deleted_bp=None,nontriplet_indels=None)
    if len(hits)!=1: return r
    h=hits[0]
    if (int(h[2]),int(h[3]),int(h[7]),int(h[8]),h[4])!=(0,len(y),0,len(x),'+'): return r
    cs=next((v[5:] for v in h[12:] if v.startswith('cs:Z:')),None)
    if cs is None: return r
    tokens=re.findall(r'=[A-Za-z]+|:[0-9]+|\*[A-Za-z]{2}|[+-][A-Za-z]+',cs)
    if ''.join(tokens)!=cs: return r
    ins=[len(t)-1 for t in tokens if t[0]=='+']; dele=[len(t)-1 for t in tokens if t[0]=='-']
    if sum(ins)-sum(dele)!=len(y)-len(x): return r
    return dict(status='full_alignment',substitutions=sum(t[0]=='*' for t in tokens),insertion_events=len(ins),deletion_events=len(dele),inserted_bp=sum(ins),deleted_bp=sum(dele),nontriplet_indels=sum(n%3!=0 for n in ins+dele))
metrics=[]; changes=[]; skipped=[]
with (out/'versions.txt').open('w') as f:
    for cmd in [['minimap2','--version'],['prodigal','-v']]:
        p=subprocess.run(cmd,capture_output=True,text=True,check=True); f.write(p.stdout+p.stderr+'\n')
with (a.run/'FINAL_OUTPUT/hybracter_summary.tsv').open() as f: samples=list(csv.DictReader(f,delimiter='\t'))
for row in samples:
    s=row['Sample'];
    if a.sample and s not in a.sample: continue
    if row['Complete'].lower()!='true': skipped.append(dict(sample=s,reason='not complete')); continue
    paths=[sup/'intermediate_chromosome_assemblies'/s/f'{s}_{t}.fasta' for t in stages]
    scorefile=sup/'ale_score_summaries/complete'/f'{s}.tsv'
    if not all(p.is_file() for p in paths) or not scorefile.is_file(): skipped.append(dict(sample=s,reason='missing stage or ALE file')); continue
    seqs=[fasta(p) for p in paths]
    if any(len(x)!=1 or not x[0] for x in seqs): skipped.append(dict(sample=s,reason='not single chromosome')); continue
    seqs=[x[0] for x in seqs]
    with scorefile.open() as f: scores={r['Key']:float(r['Score']) for r in csv.DictReader(f,delimiter='\t')}
    if not all(t in scores for t in stages): skipped.append(dict(sample=s,reason='missing ALE stage')); continue
    d=out/'prodigal'/s; d.mkdir(parents=True,exist_ok=True)
    for t,p,x in zip(stages,paths,seqs):
        faa=d/f'{t}.faa'; gff=d/f'{t}.gff'
        with (d/f'{t}.log').open('w') as log: subprocess.run(['prodigal','-i',str(p),'-a',str(faa),'-o',str(gff),'-f','gff','-p','single','-g','11'],stdout=log,stderr=log,check=True)
        lengths=[len(z.rstrip('*')) for z in fasta(faa)]
        metrics.append(dict(sample=s,stage=t,chromosome_bp=len(x),sha256=hashlib.sha256(x.encode()).hexdigest(),ale=scores[t],cds=len(lengths),protein_aa=sum(lengths),mean_aa=statistics.mean(lengths),median_aa=statistics.median(lengths),proteins_lt100aa=sum(n<100 for n in lengths)))
    for i,j in pairs:
        r=compare(paths[i],paths[j],seqs[i],seqs[j]); delta=scores[stages[j]]-scores[stages[i]]
        changes.append(dict(sample=s,before=stages[i],after=stages[j],ale_delta=delta,ale_delta_per_mb=delta*1e6/len(seqs[i]),length_delta=len(seqs[j])-len(seqs[i]),**r))
    print(s, 'done',flush=True)
write('stage_metrics.tsv',metrics); write('pairwise_changes.tsv',changes); write('skipped.tsv',skipped or [dict(sample='',reason='none')]); print(f'{len(metrics)//4} samples analysed; {len(skipped)} skipped')
