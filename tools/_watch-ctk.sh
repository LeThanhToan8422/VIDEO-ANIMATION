source tools/kaggle-key.sh lthkimchung >/dev/null 2>&1
while true; do
  a=$(kaggle kernels status lthkimchung/toon-tranh-ctk 2>&1 | tail -1); b=$(kaggle kernels status lthkimchung/toon-tranh-ctk2 2>&1 | tail -1)
  ca=$(echo "$a" | grep -c "COMPLETE\|ERROR"); cb=$(echo "$b" | grep -c "COMPLETE\|ERROR")
  echo "$(date +%H:%M) ctk: $a | ctk2: $b"
  if [ "$ca" = 1 ] && [ "$cb" = 1 ]; then echo BOTH-DONE; break; fi
  sleep 120
done
