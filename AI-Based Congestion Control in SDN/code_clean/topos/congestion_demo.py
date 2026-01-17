#!/usr/bin/env python3
"""
Congestion demo topology for AI SDN controller.
Creates 4 switches in a square + cross-links.
"""

from mininet.topo import Topo

class CongestionDemoTopo(Topo):
    def build(self):
        # Add switches
        s1, s2, s3, s4 = [self.addSwitch(f's{i}') for i in range(1,5)]

        # Add hosts
        h1 = self.addHost('h1', ip='10.0.0.1')
        h2 = self.addHost('h2', ip='10.0.0.2')

        # Square + diagonals
        self.addLink(s1, s2, bw=10)
        self.addLink(s2, s3, bw=10)
        self.addLink(s3, s4, bw=10)
        self.addLink(s4, s1, bw=10)
        self.addLink(s1, s3, bw=5)  # diagonal with limited bw
        self.addLink(s2, s4, bw=5)

        # Host connections
        self.addLink(h1, s1, bw=10)
        self.addLink(h2, s3, bw=10)

topos = {'congestion_demo': (lambda: CongestionDemoTopo())}
