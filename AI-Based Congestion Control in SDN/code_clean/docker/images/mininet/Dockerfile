FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

# Core tools + OVS + Mininet + Python
RUN apt-get update && apt-get install -y --no-install-recommends \
    sudo iproute2 iputils-ping iperf3 net-tools tcpdump tmux curl ca-certificates \
    openvswitch-switch mininet python3 python3-pip \
 && rm -rf /var/lib/apt/lists/*

# Entry script to start OVS and keep container ready for mn
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

# Keep bash as default; entrypoint starts OVS first
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["bash"]
