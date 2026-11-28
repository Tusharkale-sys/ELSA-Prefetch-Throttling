#!/usr/bin/env python3
"""Reproduce the 28 historical E1-A/E2 workload-bootstrap intervals and associated statistics."""
import csv, json, math, random, re, statistics, argparse
from pathlib import Path
from collections import Counter, defaultdict

def need(ok,msg):
    if not ok: raise RuntimeError(msg)
def rows(root,p,n):
    with (root/p).open(encoding='utf-8',newline='') as f: r=list(csv.DictReader(f))
    need(len(r)==n and len({x['record_id'] for x in r})==n,'ROWS '+p)
    return r
def grid(rs):
    d={}
    for r in rs:
        k=(int(r['workload_index']),r['arm'])
        need(k not in d,'DUPLICATE GRID '+str(k))
        d[k]=int(r['instructions'])/int(r['cycles'])
    return d
def gm(xs): return 100*math.expm1(statistics.fmean(xs))
def logs(d,a,b,indices): return [math.log(d[i,a]/d[i,b]) for i in indices]
def boot(xs,rng,transform=lambda x:x):
    n=len(xs)
    v=sorted(sum(xs[rng.randrange(n)] for _ in range(n))/n for _ in range(20000))
    return [transform(v[500]),transform(v[19499])]
def sign(w,l):
    n=w+l
    return min(1.0,2*sum(math.comb(n,j) for j in range(min(w,l)+1))/2**n) if n else 1.0
def one(lines,prefix):
    matches=[l for l in lines if l.startswith(prefix)]
    need(len(matches)==1,'REPORT LINE '+prefix)
    return matches[0]
def field(line,key):
    m=re.search(r'(?<![A-Za-z0-9_])'+re.escape(key)+r'=\s*([+-]?\d+(?:\.\d+)?)',line)
    need(m is not None,'MISSING FIELD '+key+' '+line)
    return m.group(1)
def eq(v,t,n,label):
    need(format(v,'.'+str(n)+'f')==format(float(t),'.'+str(n)+'f'),'MISMATCH '+label+' calculated='+str(v)+' expected='+str(t))
def ci_check(ci,line,label):
    m=re.search(r'(?:WORKLOAD_BOOT95(?:_PP|_RATIO_CHANGE)?|BOOT95)=\[\s*([+-]?[\d.]+)%?\s*,\s*([+-]?[\d.]+)%?\s*\]',line)
    need(m is not None,'MISSING CI '+label)
    for v,t in zip(ci,m.groups()): eq(v,t,5,label+' CI')
def wtl(line,key,expected,label):
    m=re.search(re.escape(key)+r'=(\d+)/(\d+)/(\d+)',line)
    need(m is not None and tuple(map(int,m.groups()))==tuple(expected),'WTL '+label)
def analyze(root,verbose=False):
    base='provenance/followup/frozen_reports/'
    a=(root/(base+'E1_021_INTEGRITY_IPC_AUDIT.txt')).read_text().splitlines()
    p=(root/(base+'E1_025_P3_ACTION_HISTOGRAM_AUDIT.txt')).read_text().splitlines()
    b=(root/(base+'E2_008_INTEGRITY_P5_P8_AUDIT.txt')).read_text().splitlines()
    e1rs=rows(root,'results/followup/E1A/per_run.csv',288)
    e1={rate:grid([r for r in e1rs if int(r['rate_mtps'])==rate]) for rate in (400,800,1600)}
    e2=grid(rows(root,'results/followup/E2/per_run.csv',192))
    I=list(range(1,25)); checks={}; point_checks=0
    def record(label,ci,line,estimate):
        need(label not in checks,'DUPLICATE CHECK '+label)
        ci_check(ci,line,label)
        checks[label]={'estimate':estimate,'ci95':ci,'historical_report_line':line,'match_at_reported_precision':True}
        if verbose: print('HISTORICAL_INTERVAL_PASS',label,*(format(x,'+.5f') for x in ci),flush=True)
    def perf(label,d,num,den,indices,rng,line,gkey):
        nonlocal point_checks
        xs=logs(d,num,den,indices)
        w=sum(x>1e-12 for x in xs); l=sum(x< -1e-12 for x in xs)
        estimate=gm(xs)
        eq(estimate,field(line,gkey),5,label+' GM')
        eq(statistics.median([100*math.expm1(x) for x in xs]),field(line,'MEDIAN'),5,label+' median')
        wtl(line,'W/T/L',(w,len(xs)-w-l,l),label)
        eq(sign(w,l),field(line,'SIGN_P'),6,label+' sign')
        point_checks+=4
        ci=boot(xs,rng,lambda x:100*math.expm1(x))
        record(label,ci,line,estimate)
        return estimate
    pairs=[('NEW5','OLD4'),('NEW5','A1'),('OLD4','A1'),('NEW5','F0')]
    rng=random.Random(20261118)
    for num,den in pairs:
        header='COMPARISON='+num+'_vs_'+den
        k=a.index(header)
        for rate in (400,800,1600):
            matches=[l for l in a[k+1:k+4] if re.match(r'RATE=\s*'+str(rate)+r'\s',l)]
            need(len(matches)==1,'E1 REPORT '+header+' '+str(rate))
            perf('E1A/'+str(rate)+'/'+num+'/'+den,e1[rate],num,den,I,rng,matches[0],'GM_GAIN')
    seed=20261119
    for j,(num,den) in enumerate(pairs+[('F0','A1')],1):
        label=num+'_vs_'+den
        perf('E2/'+label,e2,num,den,I,random.Random(seed+j),one(b,label+' N='),'GM')
    old=perf('P6/E1_400',e1[400],'NEW5','OLD4',I,random.Random(seed+51),one(b,'E1_400_NEW5_vs_OLD4 N='),'GM')
    new=perf('P6/E2_400',e2,'NEW5','OLD4',I,random.Random(seed+52),one(b,'E2_400_NEW5_vs_OLD4 N='),'GM')
    xs=[x-y for x,y in zip(logs(e2,'NEW5','OLD4',I),logs(e1[400],'NEW5','OLD4',I))]
    line=one(b,'P6_PAIRED_ARCHITECTURE_GAIN_RATIO_CHANGE=')
    eq(gm(xs),field(line,'P6_PAIRED_ARCHITECTURE_GAIN_RATIO_CHANGE'),5,'P6 estimate')
    eq(new-old,field(line,'GM_DIFFERENCE_IN_PERCENTAGE_POINTS'),5,'P6 pp')
    point_checks+=2
    record('P6/paired',boot(xs,random.Random(seed+53),lambda x:100*math.expm1(x)),line,gm(xs))
    exclusions=[('EXCLUDE_MCF',{1}),('EXCLUDE_XALANCBMK',{22}),('EXCLUDE_BOTH',{1,22})]
    for name,ex in exclusions:
        perf('P6/'+name,e2,'NEW5','OLD4',[i for i in I if i not in ex],random.Random(seed+59+len(ex)+min(ex)),one(b,'E2_P6_'+name+' N='),'GM')
    fixed=('F0','F1','F2','F4','F8'); old_s=[]; new_s=[]; unique=Counter(); tied_count=Counter()
    for i in I:
        best=max(e2[i,k] for k in fixed)
        tied=[k for k in fixed if math.isclose(e2[i,k],best,rel_tol=1e-12,abs_tol=1e-12)]
        line=one(b,'W%02d WINNERS='%i)
        need(re.search(r'WINNERS=(\S+)',line).group(1).split('+')==tied,'WINNERS '+str(i))
        (unique if len(tied)==1 else tied_count).update(tied)
        so=max(0,100*(best/e2[i,'OLD4']-1)); sn=max(0,100*(best/e2[i,'NEW5']-1))
        eq(best,field(line,'BEST_FIXED_IPC'),9,'oracle best')
        eq(so,field(line,'OLD4_SHORTFALL'),5,'oracle old')
        eq(sn,field(line,'NEW5_SHORTFALL'),5,'oracle new')
        old_s.append(so); new_s.append(sn); point_checks+=4
    for prefix,counts in [('P5_FIXED_CAP_UNIQUE_WINNER_COUNTS=',unique),('P5_FIXED_CAP_TIED_WINNER_COUNTS=',tied_count)]:
        need(one(b,prefix)==prefix+','.join(k+':'+str(counts[k]) for k in fixed),'P5 counts')
        point_checks+=1
    delta=[x-y for x,y in zip(old_s,new_s)]
    for arm,vals in [('OLD4',old_s),('NEW5',new_s)]:
        key='P7_'+arm+'_MEAN_CLIPPED_FIXED_ORACLE_SHORTFALL'
        eq(statistics.fmean(vals),field(one(b,key+'='),key),5,key); point_checks+=1
    line=one(b,'P7_OLD4_MINUS_NEW5_SHORTFALL=')
    eq(statistics.fmean(delta),field(line,'P7_OLD4_MINUS_NEW5_SHORTFALL'),5,'P7 reduction'); point_checks+=1
    record('P7',boot(delta,random.Random(seed+81)),line,statistics.fmean(delta))
    for name,ex in exclusions:
        key='P7_'+name+'_OLD_MINUS_NEW_SHORTFALL_PP'
        eq(statistics.fmean([delta[i-1] for i in I if i not in ex]),field(one(b,key+'='),key),5,key); point_checks+=1
    h=defaultdict(dict)
    for r in rows(root,'results/followup/NEW5_action_histograms.csv',96):
        key=(r['study'],int(r['rate_mtps'])); i=int(r['workload_index']); n=int(r['total_epochs']); o=int(r['off_epochs'])
        need(i not in h[key],'DUPLICATE HIST')
        need(0<=o<=n,'HIST COUNTS')
        if n==0: need(i==13 and r['off_share_pct']=='NA','ZERO EPOCH')
        h[key][i]=o/n if n else None
    def changes(k1,k2):
        need(set(h[k1])==set(h[k2])==set(I),'HIST GRID')
        v=[100*(h[k2][i]-h[k1][i]) for i in I if h[k1][i] is not None and h[k2][i] is not None]
        need(len(v)==23,'HIST VALID COUNT'); return v
    def off_check(label,xs,line,mean_key,median_key,wtl_key,sign_key,rng,decline_first):
        nonlocal point_checks
        w=sum(x>1e-10 for x in xs); l=sum(x< -1e-10 for x in xs); t=len(xs)-w-l
        eq(statistics.fmean(xs),field(line,mean_key),5,label+' mean')
        eq(statistics.median(xs),field(line,median_key),5,label+' median')
        wtl(line,wtl_key,(l,t,w) if decline_first else (w,t,l),label)
        eq(sign(w,l),field(line,sign_key),6,label+' sign'); point_checks+=4
        record(label,boot(xs,rng),line,statistics.fmean(xs))
    for lo,hi in [(400,800),(800,1600),(400,1600)]:
        line=one(p,'TREND=%d_TO_%d '%(lo,hi))
        off_check('P3/%d/%d'%(lo,hi),changes(('E1A',lo),('E1A',hi)),line,'MEAN_DELTA_PP','MEDIAN_DELTA_PP','DECLINE/TIE/INCREASE','SIGN_TWO_SIDED_P',random.Random(20261118+lo*10000+hi),True)
    off_check('P8',changes(('E1A',400),('E2',400)),one(b,'P8_PAIRED_VALID_N='),'MEAN_E2_MINUS_E1_PP','MEDIAN_PP','INCREASE/TIE/DECREASE','SIGN_P',random.Random(seed+91),False)
    need(len(checks)==28,'INTERVAL ACCOUNTING')
    return {'schema':'elsa-v2-historical-statistics-v1','bootstrap_draws':20000,'bootstrap_unit':'matched_workload','endpoint_indices':[500,19499],'intervals_verified':len(checks),'additional_statistic_checks':point_checks,'checks':checks,'oracle_winner_counts':{k:unique[k] for k in fixed},'oracle_tied_counts':{k:tied_count[k] for k in fixed},'scope':'E1-A/E2 historical statistics at reported precision; not a new experiment'}
def main():
    p=argparse.ArgumentParser(); p.add_argument('--repo-root',type=Path,default=Path(__file__).resolve().parents[2]); args=p.parse_args()
    print(json.dumps(analyze(args.repo_root),indent=2,sort_keys=True,allow_nan=False))
if __name__=='__main__': main()
