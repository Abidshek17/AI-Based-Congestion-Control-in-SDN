
#!/bin/bash
set -e
cd docker
docker compose run --rm --privileged --network host mininet bash -lc "mn --controller=remote,ip=127.0.0.1,port=6633 --topo linear,3 --link=tc,bw=10,delay=5ms"
