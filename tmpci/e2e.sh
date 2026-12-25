# usage: e2e.sh <label>; runs the installed CLI against the stand-in server
port=8123
for plan in PWP PPP PW; do
  n=${#plan}; port=$((port+1))
  python3 tmpci/stub.py $port $plan & pid=$!; sleep 1
  echo "=== $1 plan=$plan trials=$n: run"
  (cd /tmp && rm -rf w && mkdir w && cd w && uv run --project "$2" tool-eval-bench run --base-url http://127.0.0.1:$port --model stub --scenarios TC-01 TC-02 TC-03 TC-04 TC-05 --trials $n --no-live > out.txt 2>&1; echo "exit $?"; grep -E "Trials:|Score:|Median:|95% CI" out.txt | tail -4 || tail -40 out.txt; find . -name "*_summary.md" -exec grep "95% CI" {} +; [ -n "$(grep '95% CI' out.txt)" ] || tail -40 out.txt)
  kill $pid; python3 tmpci/stub.py $((port+20)) $plan & pid=$!; sleep 1
  echo "=== $1 plan=$plan trials=$n: --json / matrix"
  (cd /tmp/w && uv run --project "$2" tool-eval-bench run --base-url http://127.0.0.1:$((port+20)) --model stub --scenarios TC-01 TC-02 TC-03 TC-04 TC-05 --trials $n --json 2>/dev/null | python3 -c "import json,sys; d=json.load(sys.stdin); print({k:v for k,v in d['trial_statistics'].items() if k.startswith('final')},'top-level final_score',d['final_score'])")
  kill $pid; python3 tmpci/stub.py $((port+40)) $plan & pid=$!; sleep 1
  (cd /tmp && rm -rf m && mkdir m && cd m && uv run --project "$2" tool-eval-bench matrix --base-url http://127.0.0.1:$((port+40)) --model stub --scenarios TC-01 TC-02 TC-03 TC-04 TC-05 --temperatures 0.7 --trials $n > out.txt 2>&1; echo "matrix exit $?"; grep -r "95% CI" . --include=*_summary.md; grep -rh -A3 '"final_score_ci95"' --include=*.json . || tail -15 out.txt)
  kill $pid
done
