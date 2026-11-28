
#!/usr/bin/env python3
"""ELSA v2 portable numerical reproduction."""
import csv
import re
import json
import math
import random
import statistics
import argparse
from pathlib import Path
from fractions import Fraction
from collections import defaultdict,Counter

NBOOT = 20000
INDEPENDENT_SEED = 20261116

def need(ok,msg):
    if not ok:
        raise RuntimeError(msg)

def mean(xs):
    need(bool(xs),"EMPTY_SAMPLE")
    return math.fsum(xs)/len(xs)

def gm(xs):
    return 100*math.expm1(mean(xs))

def check(x,expected,digits=5):
    got = format(x,"+."+str(digits)+"f")
    need(got==expected,"POINT_MISMATCH: "+got+" != "+expected)

def load(root,name,n):
    with (root/name).open("r",encoding="utf-8",newline="") as f:
        rows = list(csv.DictReader(f))

    need(
        len(rows)==n
        and len({r["record_id"] for r in rows})==n,
        "ROW_COUNT_OR_ID_MISMATCH: "+name
    )

    return rows

def group(rows):
    g = defaultdict(dict)

    for r in rows:
        need(r["arm"] not in g[r["unit"]],"DUPLICATE_ARM")
        g[r["unit"]][r["arm"]] = r

    return dict(g)

def ratios(g,a,b,metric):
    out = {}

    for k,arms in sorted(g.items()):
        x,y = arms[a],arms[b]

        need(x["seed"]==y["seed"],"UNMATCHED_SEED")

        need(
            not x.get("analysis_scope","").startswith("QUARANTINED")
            and not y.get("analysis_scope","").startswith("QUARANTINED"),
            "QUARANTINED_COMPARISON"
        )

        p,q = float(x[metric]),float(y[metric])

        need(
            math.isfinite(p) and math.isfinite(q)
            and p>0 and q>0,
            "INVALID_RATIO"
        )

        out[k] = math.log(p/q)

    return out

def sign_p(w,l):
    n = w+l

    if not n:
        return 1.0

    return min(
        1.0,
        2*sum(math.comb(n,j) for j in range(min(w,l)+1))/2**n
    )

def boot(xs,transform,rng):
    n = len(xs)
    need(n>0,"EMPTY_BOOTSTRAP")

    vals = sorted(
        sum(xs[rng.randrange(n)] for _ in range(n))/n
        for _ in range(NBOOT)
    )

    return [
        transform(vals[int(.025*NBOOT)]),
        transform(vals[int(.975*NBOOT)-1])
    ]

def summarize(xs,log=False):
    transform = (
        lambda x:100*math.expm1(x)
    ) if log else (lambda x:x)

    w = sum(x>0 for x in xs)
    l = sum(x<0 for x in xs)

    return {
        "n":len(xs),
        "estimate":transform(mean(xs)),
        "median":statistics.median([transform(x) for x in xs]),
        "exact_sign_w_t_l":[w,len(xs)-w-l,l],
        "exact_sign_p":sign_p(w,l),
        "independent_bootstrap95":boot(
            xs,transform,random.Random(INDEPENDENT_SEED)
        )
    }

def subset(vals,g,excluded):
    return [
        x for k,x in sorted(vals.items())
        if not any(
            name in next(iter(g[k].values()))["workload"].lower()
            for name in excluded
        )
    ]

def analyze(root,verbose=True):
    root = Path(root)

    def emit(*args):
        if verbose:
            print(*args,flush=True)

    final = {
        k:load(root,"results/final617/"+k+"/per_run.csv",n)
        for k,n in {
            "MASTER14":336,
            "E32_128":72,
            "PROSPECTIVE72":72,
            "T5_112":112,
            "HELDOUT25":25
        }.items()
    }

    follow = {
        k:load(root,"results/followup/"+k+"/per_run.csv",n)
        for k,n in {
            "C0_C1":24,
            "B1":48,
            "B2":48,
            "E1A":288,
            "E2":192
        }.items()
    }

    flat = [r for rows in follow.values() for r in rows]

    need(
        len(flat)==600
        and len({r["physical_execution_id"] for r in flat})==544
        and sum(int(r["reused"]) for r in flat)==56,
        "FOLLOWUP_ACCOUNTING_MISMATCH"
    )

    need(
        sum(
            r["analysis_scope"].startswith("QUARANTINED")
            for r in final["E32_128"]
        )==48,
        "QUARANTINE_MISMATCH"
    )

    result = {
        "schema":"elsa-v2-portable-analysis-v2",
        "coverage":{
            "final617":617,
            "followup_logical":600,
            "followup_physical":544,
            "reuse":56,
            "quarantined_historical_records":48
        },
        "comparisons":{},
        "bootstrap":{
            "draws":NBOOT,
            "independent_seed":INDEPENDENT_SEED,
            "unit":"matched_workload",
            "percentiles":"historical_order_statistic_indices",
            "independent_intervals_not_manuscript_replacements":True
        },
        "sign_test_tie_rule":"exact_zero_independent_analysis"
    }

    def compare(label,g,a,b,metric,expected,digits=5):
        xs = ratios(g,a,b,metric)
        s = summarize(list(xs.values()),True)
        check(s["estimate"],expected,digits)
        result["comparisons"][label] = s
        emit("POINT_PASS",label,format(s["estimate"],"+.8f"))
        return xs

    broad = group(final["MASTER14"])

    for a,b,metric,expected in (
        ("OLD4","A1","ipc_reported","+3.7785"),
        ("NEW5","A1","ipc_reported","+4.0955"),
        ("NEW5","OLD4","ipc_reported","+0.3054"),
        ("OLD4","A1","dram_completed_transactions","-7.9167"),
        ("NEW5","A1","dram_completed_transactions","-9.6834"),
        ("NEW5","OLD4","dram_completed_transactions","-1.9186"),
        ("F0","A1","dram_completed_transactions","-10.9390")
    ):
        compare("Broad24/"+metric+"/"+a+"/"+b,broad,a,b,metric,expected,4)

    totals = {
        a:sum(int(arms[a]["dram_completed_transactions"]) for arms in broad.values())
        for a in ("A1","OLD4","NEW5","F0")
    }

    need(
        totals=={
            "A1":22127021,
            "OLD4":19481399,
            "NEW5":18729915,
            "F0":18283533
        },
        "DRAM_TOTAL_MISMATCH"
    )

    result["broad24_dram_totals"] = totals

    prospective = group(final["PROSPECTIVE72"])

    for name,expected in (
        ("MCF","+7.2278"),
        ("LBM","+0.0108"),
        ("ALL","+3.9581")
    ):
        g = {
            k:v for k,v in prospective.items()
            if name=="ALL" or k.upper().startswith(name)
        }

        compare("Prospective/"+name,g,"NEW5","OLD4","ipc_reported",expected,4)

    compare(
        "T5_112/ALL",group(final["T5_112"]),
        "NEW5","OLD4","ipc_reported","+0.4296",4
    )

    metric = "ipc_from_counters"

    for build,expected in (
        ("C0_PRIME","+4.44046"),
        ("C1","+5.09754")
    ):
        g = group([
            r for r in follow["C0_C1"]
            if r["build"]==build
        ])

        compare("C0_C1/"+build,g,"NEW5","OLD4",metric,expected)

    for name,expected in (
        ("B1","+0.42050686"),
        ("B2","+0.30387742")
    ):
        compare(name+"/NEW5/OLD4",group(follow[name]),"NEW5","OLD4",metric,expected,8)

    e1 = {
        rate:group([
            r for r in follow["E1A"]
            if int(r["rate_mtps"])==rate
        ])
        for rate in (400,800,1600)
    }

    e2 = group(follow["E2"])

    need(
        all(len(g)==24 for g in e1.values())
        and len(e2)==24,
        "WORKLOAD_COUNT_MISMATCH"
    )

    e1_expected = (
        ("NEW5","OLD4",("+0.42051","+0.14084","+0.04788")),
        ("NEW5","A1",("+4.17909","+2.16569","+0.95139")),
        ("OLD4","A1",("+3.74284","+2.02200","+0.90308")),
        ("NEW5","F0",("+0.34226","+0.56996","+0.83761"))
    )

    # Reconstruct E1 historical shared RNG stream.
    # An interval is marked matching only if both endpoints agree.
    historical_rng = random.Random(20261118)

    e1_report = (
        root/"provenance/followup/frozen_reports/E1_021_INTEGRITY_IPC_AUDIT.txt"
    ).read_text(encoding="utf-8")

    historical_intervals = {}
    current = None

    for line in e1_report.splitlines():
        m = re.fullmatch(r"COMPARISON=(\w+)_vs_(\w+)",line.strip())

        if m:
            current = m.groups()
            continue

        m = re.search(
            r"RATE=\s*(\d+).*BOOT95=\[([+-][\d.]+)%,([+-][\d.]+)%\]",
            line
        )

        if m and current:
            historical_intervals[
                (current[0],current[1],int(m.group(1)))
            ] = (m.group(2),m.group(3))

    need(len(historical_intervals)==12,"HISTORICAL_INTERVAL_SCHEMA")

    e1_boot = {}

    for a,b,expected in e1_expected:
        for rate,value in zip((400,800,1600),expected):
            label = "E1A/{}/{}/{}".format(rate,a,b)

            xs = compare(label,e1[rate],a,b,metric,value)

            ci = boot(
                list(xs.values()),
                lambda x:100*math.expm1(x),
                historical_rng
            )

            observed = tuple(format(x,"+.5f") for x in ci)
            target = historical_intervals[(a,b,rate)]

            e1_boot[label] = {
                "regenerated":ci,
                "frozen":target,
                "exact_at_reported_precision":observed==target
            }

    result["E1_historical_bootstrap_candidate"] = e1_boot

    emit(
        "E1_HISTORICAL_BOOTSTRAP_MATCHES",
        sum(v["exact_at_reported_precision"] for v in e1_boot.values()),
        "/12"
    )

    for a,b,expected in (
        ("NEW5","OLD4","+0.68148"),
        ("NEW5","A1","+4.45935"),
        ("OLD4","A1","+3.75229"),
        ("NEW5","F0","+0.17445"),
        ("F0","A1","+4.27744")
    ):
        compare("E2/"+a+"/"+b,e2,a,b,metric,expected)

    need(len(result["comparisons"])==32,"MAIN_COMPARISON_COUNT")

    exclusions = (
        ("ALL",()),
        ("EXCLUDE_MCF",("mcf",)),
        ("EXCLUDE_XALANCBMK",("xalancbmk",)),
        ("EXCLUDE_BOTH",("mcf","xalancbmk"))
    )

    result["e1_sensitivity"] = {}

    for (name,excluded),expected in zip(
        exclusions,
        (
            ("+0.42051","+0.14084","+0.04788"),
            ("+0.20633","-0.00511","-0.07868"),
            ("+0.18547","+0.04523","+0.04687"),
            ("-0.04855","-0.11154","-0.08547")
        )
    ):
        vals = []

        for rate,target in zip((400,800,1600),expected):
            g = e1[rate]
            value = gm(subset(ratios(g,"NEW5","OLD4",metric),g,excluded))
            check(value,target)
            vals.append(value)

        result["e1_sensitivity"][name] = vals

    x = ratios(e1[400],"NEW5","OLD4",metric)
    y = ratios(e2,"NEW5","OLD4",metric)

    need(set(x)==set(y),"P6_PAIRING_MISMATCH")

    result["P6"] = summarize([y[k]-x[k] for k in sorted(x)],True)
    check(result["P6"]["estimate"],"+0.25988")

    result["P6_difference_pp"] = gm(list(y.values()))-gm(list(x.values()))
    check(result["P6_difference_pp"],"+0.26098")

    result["e2_sensitivity"] = {}

    for (name,excluded),target in zip(
        exclusions,
        ("+0.68148","+0.18138","+0.45290","-0.07901")
    ):
        v = gm(subset(y,e2,excluded))
        check(v,target)
        result["e2_sensitivity"][name] = v

    # ==========================================
    # Corrected retrospective fixed-cap oracle.
    # ==========================================

    frozen_report = (
        root/"provenance/followup/frozen_reports/E2_008_INTEGRITY_P5_P8_AUDIT.txt"
    ).read_text(encoding="utf-8")

    expected_rows = {}

    pattern = (
        r"^W(\d{2}) WINNERS=(\S+) "
        r"BEST_FIXED_IPC=([\d.]+) "
        r"OLD4_SHORTFALL=([\d.]+)% "
        r"NEW5_SHORTFALL=([\d.]+)%"
    )

    for match in re.finditer(pattern,frozen_report,re.MULTILINE):
        index,winners,best,old,new = match.groups()

        expected_rows[int(index)] = {
            "winners":winners.split("+"),
            "best":best,
            "OLD4":old,
            "NEW5":new
        }

    need(
        set(expected_rows)==set(range(1,25)),
        "FROZEN_ORACLE_ROW_SCHEMA_MISMATCH"
    )

    caps = ("F0","F1","F2","F4","F8")

    matches = {
        "best_fixed_denominator":0,
        "adaptive_ipc_denominator":0
    }

    oracle = []

    for unit,arms in sorted(e2.items()):
        idx = int(arms["NEW5"]["workload_index"])

        ipcs = {
            a:Fraction(int(r["instructions"]),int(r["cycles"]))
            for a,r in arms.items()
        }

        best = max(ipcs[a] for a in caps)

        expected = expected_rows[idx]

        need(
            format(float(best),".9f")==expected["best"],
            "BEST_FIXED_IPC_MISMATCH: "+unit
        )

        row = {
            "unit":unit,
            "workload":arms["NEW5"]["workload"],
            "workload_index":idx,
            "best_fixed_ipc":float(best),
            "exact_winners":[a for a in caps if ipcs[a]==best],
            "historical_winners":expected["winners"],
            "shortfalls":{}
        }

        for arm in ("OLD4","NEW5"):
            actual = ipcs[arm]

            gap = max(Fraction(0),best-actual)

            candidates = {
                "best_fixed_denominator":float(100*gap/best),
                "adaptive_ipc_denominator":float(100*gap/actual)
            }

            row["shortfalls"][arm] = candidates

            for name,value in candidates.items():
                if format(value,".5f")==expected[arm]:
                    matches[name] += 1

        oracle.append(row)

    emit("ORACLE_DEFINITION_MATCH_COUNTS",matches)

    valid = [k for k,v in matches.items() if v==48]

    need(
        len(valid)==1,
        "ORIGINAL_ORACLE_DEFINITION_NOT_UNIQUELY_REPRODUCED"
    )

    convention = valid[0]

    emit("HISTORICAL_ORACLE_DEFINITION",convention)

    old = []
    new = []

    for row in oracle:
        a = row["shortfalls"]["OLD4"][convention]
        b = row["shortfalls"]["NEW5"][convention]

        row["OLD4_shortfall_pct"] = a
        row["NEW5_shortfall_pct"] = b

        old.append(a)
        new.append(b)

    delta = [a-b for a,b in zip(old,new)]

    check(mean(old),"+1.13373")
    check(mean(new),"+0.41543")
    check(mean(delta),"+0.71829")

    exact_winner_matches = sum(
        set(r["exact_winners"])==set(r["historical_winners"])
        for r in oracle
    )

    result["oracle"] = {
        "definition":convention,
        "per_record_shortfall_matches":48,
        "OLD4_mean_shortfall_pct":mean(old),
        "NEW5_mean_shortfall_pct":mean(new),
        "paired_reduction_pp":summarize(delta),
        "per_workload":oracle,
        "exact_winner_matches":exact_winner_matches,
        "historical_winner_tolerance_verified":False,
        "retrospective_not_deployable":True,
        "sensitivity":{}
    }

    for (name,excluded),target in zip(
        exclusions,
        ("+0.71829","+0.18869","+0.48196","-0.08246")
    ):
        values = [
            r["OLD4_shortfall_pct"]-r["NEW5_shortfall_pct"]
            for r in oracle
            if not any(
                term in r["workload"].lower()
                for term in excluded
            )
        ]

        value = mean(values)
        check(value,target)

        result["oracle"]["sensitivity"][name] = value

    emit("ORACLE_PER_RECORD_SHORTFALLS=48/48 PASS")
    emit("ORACLE_OLD4_MEAN",format(mean(old),".5f"))
    emit("ORACLE_NEW5_MEAN",format(mean(new),".5f"))
    emit("ORACLE_REDUCTION_PP",format(mean(delta),".5f"))
    emit("EXACT_FIXED_WINNER_MATCHES",exact_winner_matches,"/24")

    # ==========================================
    # OFF-selection histogram reproduction.
    # ==========================================

    hist = load(
        root,
        "results/followup/NEW5_action_histograms.csv",
        96
    )

    hg = defaultdict(dict)
    zero = []

    for r in hist:
        key = (r["study"],int(r["rate_mtps"]))
        idx = int(r["workload_index"])

        need(idx not in hg[key],"DUPLICATE_HISTOGRAM")

        total = int(r["total_epochs"])
        off = int(r["off_epochs"])

        counts = [
            int(r[k]) for k in (
                "cap1_epochs","cap2_epochs",
                "cap4_epochs","cap8_epochs","off_epochs"
            )
        ]

        need(
            all(n>=0 for n in counts)
            and sum(counts)==total,
            "HISTOGRAM_SUM_MISMATCH"
        )

        if total:
            share = Fraction(off,total)
        else:
            need(
                idx==13 and r["off_share_pct"]=="NA",
                "ZERO_EPOCH_RULE_MISMATCH"
            )

            share = None
            zero.append(r["record_id"])

        hg[key][idx] = (share,off,total,r["workload"])

    need(len(zero)==4,"ZERO_EPOCH_COUNT_MISMATCH")

    expected_hist = {
        ("E1A",400):(12783,24776,"+28.32961","+51.59428"),
        ("E1A",800):(13202,24776,"+26.71363","+53.28544"),
        ("E1A",1600):(11863,24776,"+21.13001","+47.88101"),
        ("E2",400):(14674,26499,"+28.97460","+55.37567")
    }

    shares = {}
    result["histograms"] = {}

    for key,expected in expected_hist.items():
        rows = hg[key]

        need(
            set(rows)==set(range(1,25)),
            "HISTOGRAM_GRID_MISMATCH"
        )

        valid = {
            k:v[0] for k,v in rows.items()
            if v[0] is not None
        }

        need(len(valid)==23,"HISTOGRAM_VALID_COUNT")

        off = sum(v[1] for v in rows.values())
        total = sum(v[2] for v in rows.values())

        need((off,total)==expected[:2],"EPOCH_TOTAL_MISMATCH")

        equal = float(100*sum(valid.values())/23)
        pooled = float(100*Fraction(off,total))

        check(equal,expected[2])
        check(pooled,expected[3])

        shares[key] = valid

        result["histograms"]["{}/{}".format(*key)] = {
            "off_epochs":off,
            "total_epochs":total,
            "valid_workloads":23,
            "equal_workload_share_pct":equal,
            "pooled_epoch_share_pct":pooled
        }

    for a,b,label,target in (
        (400,800,"P3_400_800","-1.61598"),
        (800,1600,"P3_800_1600","-5.58362"),
        (400,1600,"P3_400_1600","-7.19960")
    ):
        aa,bb = shares[("E1A",a)],shares[("E1A",b)]

        need(set(aa)==set(bb),"P3_PAIRING_MISMATCH")

        xs = [float(100*(bb[k]-aa[k])) for k in sorted(aa)]

        result[label] = summarize(xs)
        check(result[label]["estimate"],target)

    a,b = shares[("E1A",400)],shares[("E2",400)]

    need(set(a)==set(b),"P8_PAIRING_MISMATCH")

    p8 = {k:float(100*(b[k]-a[k])) for k in sorted(a)}

    result["P8"] = summarize(list(p8.values()))
    check(result["P8"]["estimate"],"+0.64499")

    result["P8_sensitivity"] = {}

    for (name,excluded),target in zip(
        exclusions,
        ("+0.64499","+0.67656","+0.26613","+0.28116")
    ):
        xs = [
            v for k,v in p8.items()
            if not any(
                term in hg[("E1A",400)][k][3].lower()
                for term in excluded
            )
        ]

        value = mean(xs)
        check(value,target)
        result["P8_sensitivity"][name] = value

    result["zero_epoch_records"] = sorted(zero)

    result["verification"] = {
        "principal_comparisons":"32/32 PASS",
        "oracle_shortfall_records":"48/48 PASS",
        "oracle_aggregate_checks":"3/3 PASS",
        "E1_E2_IPC_sensitivity":"PASS",
        "P3_P8_point_estimates":"PASS",
        "all_historical_bootstrap_intervals_verified":False,
        "new_simulations":0
    }

    emit("P3_P8_POINT_ESTIMATES=PASS")
    emit("ALL_PORTABLE_POINT_CHECKS=PASS")

    return result

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[2]
    )

    args = parser.parse_args()

    print(json.dumps(
        analyze(args.repo_root,verbose=False),
        indent=2,sort_keys=True,allow_nan=False
    ))

if __name__=="__main__":
    main()
