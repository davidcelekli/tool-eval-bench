"""Coverage of the shipped functions: main's bootstrap_ci and this branch's trial_mean_ci95."""
import ast, random, subprocess, sys
from statistics import mean
from scipy.stats import t as T
from tool_eval_bench.cli.run_io import _T_975, trial_mean_ci95
for df,q in enumerate(_T_975,1): assert abs(q-T.ppf(.975,df))<=5.1e-5,(df,q)
print("table equals scipy to 4 decimals; t30/z =",_T_975[-1]/1.959964)
src=subprocess.run(["git","show","origin/main:src/tool_eval_bench/cli/run_io.py"],capture_output=True,text=True,check=True).stdout
ns={"random":random,"mean":mean}
exec(compile(ast.Module([n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name=="bootstrap_ci"],[]),"m","exec"),ns)
old=ns["bootstrap_ci"]
rng=random.Random(20261224)
def bench(P): return lambda: float(round(100*sum(rng.random()<p for p in P)/len(P)))
mix=[.98]*45+[.7]*12+[.4]*12; few=[1.]*60+[.5]*5+[0.]*4; top=[1.]*66+[.9]*3
cases=[("normal(80, 4), not rounded",lambda: rng.gauss(80,4),80.)]
cases+=[(n,bench(P),100*sum(P)/len(P)) for n,P in (("69 scenarios, 24 unsure",mix),("69 scenarios, 5 coin flips",few),("69 scenarios, near 100",top))]
N,NB=20000,3000
for name,draw,mu in cases:
    for n in (2,3,5,10):
        ho=hn=none=0; w=[]
        for i in range(N):
            v=[draw() for _ in range(n)]
            if i<NB: lo,hi=old(v); ho+=lo<=mu<=hi
            c=trial_mean_ci95(v)
            if c is None: none+=1
            else: hn+=c[0]<=mu<=c[1]; w.append(c[1]-c[0])
        print(f"{name:28s} mean={mu:5.1f} trials={n:2d} main {100*ho/NB:5.1f}% | new {100*hn/(N-none):5.1f}% of the intervals shown, none shown {100*none/N:4.1f}%, mean width {mean(w):5.1f}",flush=True)
