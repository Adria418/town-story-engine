# go.sh WxH SPP shot...   draw and finish test pictures into /dev/shm/kl/p
bash t.sh /dev/shm/kl/n "$@"; /opt/tse/bin/python still_post.py /dev/shm/kl/n /dev/shm/kl/p
