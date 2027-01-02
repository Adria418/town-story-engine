# keep.sh   copies finished pictures to the disk every 30 seconds (memory is wiped if the computer restarts)
mkdir -p drawn
while :; do for f in $(ls /dev/shm/kl/film | grep 'jpg$' | grep -v part); do [ -f drawn/$f ] || { [ $(df --output=avail -m /home | tail -1) -gt 90 ] && cp /dev/shm/kl/film/${f%.jpg}.json drawn/ && cp /dev/shm/kl/film/$f drawn/$f.tmp && mv drawn/$f.tmp drawn/$f; }; done; grep -q ALLDONE /dev/shm/kl/film.log 2>/dev/null && break; sleep 30; done
