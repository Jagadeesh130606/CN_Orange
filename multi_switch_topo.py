from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.topo import Topo
from mininet.log import setLogLevel
from mininet.cli import CLI

class MultiSwitchTopo(Topo):
    def build(self):
        # 3 switches
        s1 = self.addSwitch('s1')
        s2 = self.addSwitch('s2')
        s3 = self.addSwitch('s3')

        # Hosts on s1
        h1 = self.addHost('h1', mac='10:00:00:00:00:01', ip='10.0.0.1/24')
        h2 = self.addHost('h2', mac='10:00:00:00:00:02', ip='10.0.0.2/24')

        # Hosts on s2
        h3 = self.addHost('h3', mac='10:00:00:00:00:03', ip='10.0.0.3/24')
        h4 = self.addHost('h4', mac='10:00:00:00:00:04', ip='10.0.0.4/24')

        # Host on s3
        h5 = self.addHost('h5', mac='10:00:00:00:00:05', ip='10.0.0.5/24')

        # Links: hosts to switches
        self.addLink(h1, s1)
        self.addLink(h2, s1)
        self.addLink(h3, s2)
        self.addLink(h4, s2)
        self.addLink(h5, s3)

        # Inter-switch links
        self.addLink(s1, s2)
        self.addLink(s2, s3)

def run():
    topo = MultiSwitchTopo()
    net = Mininet(
        topo=topo,
        controller=RemoteController('c0', ip='127.0.0.1', port=6633),
        switch=OVSSwitch
    )
    net.start()
    print("\n=== Topology Ready ===")
    print("Switches: s1, s2, s3")
    print("Hosts: h1-h5\n")
    CLI(net)
    net.stop()

if __name__ == '__main__':
    setLogLevel('info')
    run()
