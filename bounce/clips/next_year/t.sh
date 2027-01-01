# t.sh OUT WxH SPP shot...   test pictures, 4 at once
O=$1;R=$2;P=$3;shift 3;printf '%s\n' "$@" | TH=1 xargs -P 4 -I{} sh -c 'timeout 500 /opt/tse/bin/python still.py '$O' '$R' '$P' {} 2>&1 | grep -E "Error|line [0-9]" | head -5'
