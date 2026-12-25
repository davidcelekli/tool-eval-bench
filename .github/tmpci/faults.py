"""Break one rule at a time; every break must fail at least one test."""
import subprocess, sys
R="src/tool_eval_bench/cli/run_io.py"; S="src/tool_eval_bench/cli/scored_runners.py"
P="src/tool_eval_bench/storage/reports/summary.py"; M="src/tool_eval_bench/application/matrix.py"
T="t = _T_975[min(degrees_of_freedom, len(_T_975)) - 1]"
RET="return (round(max(0.0, center - margin), 1), round(min(100.0, center + margin), 1))"
F=[
("z instead of t",R,T,"t = 1.96"),
("population SD",R,"margin = t * stdev(scores)","margin = t * __import__('statistics').pstdev(scores)"),
("df = n",R,"degrees_of_freedom = len(scores) - 1","degrees_of_freedom = len(scores)"),
("df = n - 2",R,"degrees_of_freedom = len(scores) - 1","degrees_of_freedom = max(1, len(scores) - 2)"),
("no upper clamp",R,"min(100.0, center + margin)","center + margin"),
("no lower clamp",R,"max(0.0, center - margin)","center - margin"),
("no square root of n",R," / math.sqrt(len(scores))",""),
("divide by n, not its root",R,"math.sqrt(len(scores))","len(scores)"),
("one-sided 95% quantile for 2 df",R,"4.3027","2.9200"),
("typo in an unexercised table row",R,"2.1448","2.1484"),
("z past the table",R,T,"t = _T_975[degrees_of_freedom - 1] if degrees_of_freedom <= len(_T_975) else 1.96"),
("no fallback past the table",R,T,"t = _T_975[degrees_of_freedom - 1]"),
("ties print zero width",R,"    if len(set(scores)) < 2:\n        return None","    if len(set(scores)) < 2:\n        return (scores[0], scores[0])"),
("one graded trial prints zero width",R,"        final_score_median = sole\n        final_score_ci95 = None","        final_score_median = sole\n        final_score_ci95 = (sole, sole)"),
("matrix fallback prints zero width",M,"            final_med = final_mean\n            final_ci = None","            final_med = final_mean\n            final_ci = (final_mean, final_mean)"),
("console gives no reason",S," [dim](no spread between trials to measure)[/]",""),
("report gives no reason",P,'"— (no spread between trials to measure)"','"—"'),
("withheld report claims no spread",P,'"—" if mean_score is None else ',''),
]
TESTS=["tests/test_scored_run_integrity.py","tests/test_matrix_sweep.py","tests/test_orchestrator.py","tests/test_cli_bench.py"]
run=lambda: subprocess.run([sys.executable,"-m","pytest","-q","--tb=no","-p","no:randomly","-m","not live",*TESTS],capture_output=True,text=True)
b=run(); print("baseline:",b.stdout.strip().splitlines()[-1]); assert b.returncode==0
bad=0
for name,f,a,c in F:
    o=open(f,encoding="utf-8").read(); assert o.count(a)==1,(name,o.count(a))
    open(f,"w",encoding="utf-8").write(o.replace(a,c))
    r=run(); open(f,"w",encoding="utf-8").write(o)
    ok=r.returncode==1; bad+=not ok
    print("CAUGHT" if ok else "MISSED",name,"|",r.stdout.strip().splitlines()[-1],flush=True)
print(len(F),"faults,",bad,"missed"); sys.exit(bool(bad))
