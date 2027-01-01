# keep.sh   copies finished pictures to the disk every 20 seconds (memory is wiped if the computer restarts)
S=$(dirname "$0")/drawn; mkdir -p "$S" /dev/shm/kl/final
while :; do for f in $(ls /dev/shm/kl/final | grep json | sed 's/.json//'); do [ -f /dev/shm/kl/final/$f.jpg ] && [ ! -f $S/$f.jpg ] && cp /dev/shm/kl/final/$f.json $S/ && cp /dev/shm/kl/final/$f.jpg $S/$f.tmp && mv $S/$f.tmp $S/$f.jpg; done; grep -q ALLDONE /dev/shm/kl/final.log 2>/dev/null && [ $(ls $S/*.jpg | wc -l) -ge 785 ] && break; sleep 20; done
