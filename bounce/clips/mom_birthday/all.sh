# draws everything that is still missing, four at a time
for p in 1 2 3; do printf '%s\n' 8a 1a 7a 9c 3a 6b 8d 10b 5a 1b 2a 7b 5c 4a 9d 8f 2b 3b 1c 5b 9b 6a 4b 4c 10a 9a 8b 8e 8c | TH=1 xargs -P 4 -I{} sh -c '/opt/tse/bin/python draw.py draw 900x900 8 {} >> draw/log 2>&1 || true'; n=$(ls draw/*_[0-9][0-9][0-9].jpg | wc -l); [ $n -ge 711 ] && break; done; echo end $(date +%s) $n >> draw/log
