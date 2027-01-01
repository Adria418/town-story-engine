# test.sh OUT WxH SPP shot:frames ...   several at once
O=$1;R=$2;P=$3;shift 3;mkdir -p $O;printf '%s\n' "$@" | TH=${TH:-1} xargs -P ${J:-4} -I{} sh -c 'timeout 400 /opt/tse/bin/python draw.py '$O' '$R' '$P' {} 2>&1 | grep -E "Error|error|line [0-9]|assert" | head -6'
