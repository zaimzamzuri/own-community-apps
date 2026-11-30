#!/bin/bash
# Starts one app as Project OWN would (its folders made and owned, its web
# port published on 127.0.0.1) and waits until it answers. Usage: tools/test-app.sh NAME
set -eu
name=$1; root=$(cd "$(dirname "$0")/.." && pwd); src=$root/apps/$name
dir=$(mktemp -d); trap 'cd "$dir" && docker compose -p "t-$name" down -v >/dev/null 2>&1; sudo rm -rf "$dir"' EXIT
cp "$src/compose.yaml" "$dir/"
service=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['service'])" "$src/app.json")
port=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['port'])" "$src/app.json")
python3 - "$src/app.json" "$dir" <<'PY'
import json, os, sys
for f, uid in json.load(open(sys.argv[1])).get("folders", {}).items():
    p = os.path.join(sys.argv[2], f); os.makedirs(p, exist_ok=True); os.system("sudo chown %d:%d %s" % (uid, uid, p))
PY
printf 'services:\n  %s:\n    ports: ["127.0.0.1:18080:%s"]\n' "$service" "$port" > "$dir/override.yaml"
cd "$dir"
docker compose -p "t-$name" -f compose.yaml -f override.yaml config --quiet
docker compose -p "t-$name" -f compose.yaml -f override.yaml up -d --quiet-pull
for i in $(seq 1 60); do
  code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 http://127.0.0.1:18080/ || true)
  case $code in 2??|3??|401|403) echo "PASS $name answers ($code) after $((i*5))s"; exit 0 ;; esac
  sleep 5
done
docker compose -p "t-$name" logs --tail 30
echo "FAIL $name never answered on its port"; exit 1
