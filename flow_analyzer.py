from pox.core import core
from pox.lib.util import dpid_to_str
import pox.openflow.libopenflow_01 as of
from pox.lib.addresses import EthAddr

log = core.getLogger()

class FlowAnalyzer(object):
    def __init__(self):
        core.openflow.addListeners(self)
        self.mac_to_port = {}
        log.info("FlowAnalyzer Controller Started")

    def _handle_ConnectionUp(self, event):
        log.info("Switch connected: %s", dpid_to_str(event.dpid))
        self._install_default_rules(event)

    def _install_default_rules(self, event):
        # Drop ARP spoofing (example blocked rule)
        msg = of.ofp_flow_mod()
        msg.priority = 500
        msg.match.dl_type = 0x0806  # ARP
        msg.match.dl_src = EthAddr("aa:bb:cc:dd:ee:ff")
        # No actions = DROP
        event.connection.send(msg)
        log.info("Installed DROP rule on %s", dpid_to_str(event.dpid))

    def _handle_PacketIn(self, event):
        packet = event.parsed
        if not packet.parsed:
            return

        dpid = event.dpid
        in_port = event.port

        # Learn MAC → port mapping
        self.mac_to_port.setdefault(dpid, {})
        self.mac_to_port[dpid][packet.src] = in_port
        log.debug("Learned %s → port %s on switch %s",
                  packet.src, in_port, dpid_to_str(dpid))

        # Lookup destination
        if packet.dst in self.mac_to_port[dpid]:
            out_port = self.mac_to_port[dpid][packet.dst]

            # Install flow rule
            msg = of.ofp_flow_mod()
            msg.priority = 100
            msg.idle_timeout = 30
            msg.hard_timeout = 0
            msg.match.in_port = in_port
            msg.match.dl_src = packet.src
            msg.match.dl_dst = packet.dst
            msg.actions.append(of.ofp_action_output(port=out_port))
            event.connection.send(msg)
            log.info("Installed FORWARD rule: %s → %s via port %s",
                     packet.src, packet.dst, out_port)
        else:
            # Flood if unknown
            msg = of.ofp_packet_out()
            msg.data = event.ofp
            msg.in_port = in_port
            msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
            event.connection.send(msg)
            log.info("Flooding packet from %s on switch %s",
                     packet.src, dpid_to_str(dpid))

def launch():
    core.registerNew(FlowAnalyzer)
