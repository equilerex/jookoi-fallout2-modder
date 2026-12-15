#!/usr/bin/env bash
# Fetch body and comments for each selected issue, one at a time, 2 s apart.
# Input: _research/issues/selected.tsv (repo, number, comments, state, title).
# Skips issues that are already fetched.
# Stops on a rate-limit message. Read-only: gh issue view only.
cd "${F2_WORKSPACE:-$(dirname "$0")/../../..}/_research/issues" || exit 1
mkdir -p bodies
log=fetch.log
: > "$log"
tail -n +2 selected.tsv | while IFS=$'\t' read -r repo number comments state title; do
  out="bodies/${repo//\//_}-${number}.json"
  if [ -s "$out" ]; then
    echo "skip existing $out" >> "$log"
    continue
  fi
  err=$(mktemp)
  gh issue view "$number" --repo "$repo" --json number,title,state,labels,body,comments > "$out.tmp" 2> "$err"
  rc=$?
  if [ $rc -eq 0 ] && [ -s "$out.tmp" ]; then
    mv "$out.tmp" "$out"
    echo "ok $repo $number" >> "$log"
  else
    echo "FAIL rc=$rc $repo $number: $(tr '\n' ' ' < "$err")" >> "$log"
    rm -f "$out.tmp"
    if grep -qi "rate limit" "$err"; then
      echo "STOP rate limit at $repo $number" >> "$log"
      rm -f "$err"
      break
    fi
  fi
  rm -f "$err"
  sleep 2
done
echo "FINISHED $(ls bodies | wc -l) files" >> "$log"
