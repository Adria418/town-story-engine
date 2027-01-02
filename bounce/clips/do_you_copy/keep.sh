# keep.sh   copies finished pictures to the disk every 30 seconds (memory is wiped if the computer restarts)
mkdir -p drawn2
while :; do for f in $(ls /dev/shm/kl/film2 | grep 'jpg$' | grep -v part); do [ -f drawn2/$f ] || { [ $(df --output=avail -m /home | tail -1) -gt 90 ] && cp /dev/shm/kl/film2/${f%.jpg}.json drawn2/ && cp /dev/shm/kl/film2/$f drawn2/$f.tmp && mv drawn2/$f.tmp drawn2/$f; }; done; grep -q ALLDONE /dev/shm/kl/film2.log 2>/dev/null && break; sleep 30; done
