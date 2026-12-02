#!/usr/bin/env bash
# Final run, docs/evaluation_protocol.md §3-4 and §6.3 item 5. Run from techstore/.
# Order: A0, A1, A2, A3 for repeat 1, then repeat 2, then repeat 3; then the cache check.
set -u
D=runs/2026-12-01_final
Q=data/questions_test.jsonl
for k in 1 2 3; do
  echo "== repeat $k: A0 $(date +%H:%M:%S)"
  python cli.py --model gpt-6.1-sol --system-prompt system_prompt_original.txt --context-margin off \
    --verbosity off --no-faq --batch $Q --out $D/A0_r$k.jsonl --session final-A0-r$k
  echo "== repeat $k: A1 $(date +%H:%M:%S)"
  python cli.py --model gpt-6.1-sol --no-faq --batch $Q --out $D/A1_r$k.jsonl --session final-A1-r$k
  echo "== repeat $k: A2 $(date +%H:%M:%S)"
  python cli.py --model gpt-6-luna --no-faq --batch $Q --out $D/A2_r$k.jsonl --session final-A2-r$k
  echo "== repeat $k: A3 $(date +%H:%M:%S)"
  python cli.py --model auto --batch $Q --out $D/A3_r$k.jsonl --session final-A3-r$k
done
echo "== cache check $(date +%H:%M:%S)"
python cli.py --cache --model gpt-6.1-sol --batch $D/cache_check_input.jsonl --out $D/cache_check.jsonl \
  --session final-cache
echo "== done $(date +%H:%M:%S)"
