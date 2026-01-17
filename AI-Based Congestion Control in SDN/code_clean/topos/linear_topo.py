#!/usr/bin/env python3
"""
Simple 3-switch linear topology for AI-SDN demo.
s1 <-> s2 <-> s3 with 2 hosts (h1, h2)
"""

from mininet.topo import Topo

class LinearTopo(Topo):
    def build(self):
        # Add switches
        s1 = self.addSwitch('s1')
        s2 = self.addSwitch('s2')
        s3 = self.addSwitch('s3')

        # Add hosts
        h1 = self.addHost('h1', ip='10.0.0.1')
        h2 = self.addHost('h2', ip='10.0.0.2')

        # Add links
        self.addLink(h1, s1, bw=10)
        self.addLink(s1, s2, bw=10)
        self.addLink(s2, s3, bw=10)
        self.addLink(s3, h2, bw=10)

topos = {'linear_topo': (lambda: LinearTopo())}
