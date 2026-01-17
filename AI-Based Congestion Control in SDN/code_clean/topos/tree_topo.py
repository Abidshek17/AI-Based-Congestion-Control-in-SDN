#!/usr/bin/env python3
"""
Binary tree topology (depth 2) for AI-SDN scalability tests.
"""

from mininet.topo import Topo

class TreeTopo(Topo):
    def build(self):
        root = self.addSwitch('s1')
        child1 = self.addSwitch('s2')
        child2 = self.addSwitch('s3')

        # Root links to both children
        self.addLink(root, child1, bw=20)
        self.addLink(root, child2, bw=20)

        # Each child has a host
        self.addLink(child1, self.addHost('h1', ip='10.0.0.1'), bw=10)
        self.addLink(child2, self.addHost('h2', ip='10.0.0.2'), bw=10)

topos = {'tree_topo': (lambda: TreeTopo())}
