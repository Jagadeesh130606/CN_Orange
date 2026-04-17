# SDN Flow Analyzer with Mininet & POX

A Software-Defined Networking (SDN) project that combines a custom **Mininet multi-switch topology** with a **POX OpenFlow controller** to demonstrate L2 learning, flow rule installation, and basic ARP spoofing protection.

---

## Project Structure

```
jagadeesh/
├── multi_switch_topo.py        # Mininet topology (3 switches, 5 hosts)
└── pox/
    └── pox/
        └── ext/
            └── flow_analyzer.py    # POX controller component
```

---

## Components

### 1. `multi_switch_topo.py` — Mininet Topology

Defines a linear 3-switch topology with 5 hosts:

```
h1 ─┐
    s1 ── s2 ── s3 ── h5
h2 ─┘  h3─┘ h4─┘
```

| Node | IP Address  | MAC Address       | Connected To |
|------|-------------|-------------------|--------------|
| h1   | 10.0.0.1/24 | 10:00:00:00:00:01 | s1           |
| h2   | 10.0.0.2/24 | 10:00:00:00:00:02 | s1           |
| h3   | 10.0.0.3/24 | 10:00:00:00:00:03 | s2           |
| h4   | 10.0.0.4/24 | 10:00:00:00:00:04 | s2           |
| h5   | 10.0.0.5/24 | 10:00:00:00:00:05 | s3           |

The topology connects to a **remote POX controller** at `127.0.0.1:6633` using OVSSwitch.

---

### 2. `flow_analyzer.py` — POX Controller Component

An OpenFlow 1.0 controller module with the following behaviour:

- **MAC learning**: Builds a per-switch `mac_to_port` table from incoming packets.
- **Flow installation**: When the destination MAC is known, installs a targeted forwarding rule (idle timeout: 30 s).
- **Flooding**: When the destination MAC is unknown, floods the packet out all ports.
- **ARP spoofing protection**: On switch connect, installs a high-priority DROP rule (priority 500) for packets sourced from `aa:bb:cc:dd:ee:ff` with EtherType ARP.

---

## Prerequisites

| Dependency    | Version / Notes                       |
|---------------|---------------------------------------|
| Python        | 3.x                                   |
| Mininet       | 2.3+                                  |
| Open vSwitch  | Any recent version                    |
| POX           | Included under `jagadeesh/pox/`       |

---

## Setup & Usage

### Step 1 — Start the POX Controller

Open a terminal and launch POX with the `flow_analyzer` component:

```bash
cd jagadeesh/pox
python pox.py pox.ext.flow_analyzer
```

You should see:

```
FlowAnalyzer Controller Started
```

### Step 2 — Start the Mininet Topology

Open a **second terminal** and run the topology script (requires root):

```bash
cd jagadeesh
sudo python multi_switch_topo.py
```

Mininet will start, connect to the POX controller, and drop you into the Mininet CLI:

```
=== Topology Ready ===
Switches: s1, s2, s3
Hosts: h1-h5
```

### Step 3 — Test Connectivity

Inside the Mininet CLI:

```
mininet> pingall          # Test full mesh connectivity
mininet> h1 ping h5       # Ping across all three switches
mininet> h1 ping h3       # Ping across two switches
```

---

## How It Works

1. When a packet arrives at a switch, the controller receives a `PacketIn` event.
2. The source MAC and ingress port are recorded in the `mac_to_port` table for that switch.
3. If the destination MAC is already known, an `ofp_flow_mod` rule is pushed to the switch so future matching packets are forwarded in hardware without going to the controller.
4. If the destination MAC is unknown, the packet is flooded via `ofp_packet_out`.
5. On each new switch connection, a DROP rule is installed for any ARP packet from `aa:bb:cc:dd:ee:ff` as an example security policy.

---

## Extending the Project

- **Add more hosts or switches**: Edit `MultiSwitchTopo.build()` in `multi_switch_topo.py`.
- **Customise security rules**: Add more `ofp_flow_mod` DROP/redirect entries inside `_install_default_rules()` in `flow_analyzer.py`.
- **Adjust flow timeouts**: Change `msg.idle_timeout` and `msg.hard_timeout` in `_handle_PacketIn()`.
- **Add a new POX component**: Place it in `jagadeesh/pox/pox/ext/` and launch it alongside `flow_analyzer` with `python pox.py pox.ext.flow_analyzer pox.ext.<your_module>`.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `Connection refused` on Mininet start | Make sure POX is running **before** starting Mininet |
| `sudo` required for Mininet | OVS and network namespace operations need root |
| Pings fail after `pingall` | Wait a few seconds for flow rules to propagate, then retry |
| Port 6633 already in use | Kill any existing POX process: `pkill -f pox.py` |

---

## License

The POX framework (under `jagadeesh/pox/`) is licensed under the **Apache License 2.0** — see `jagadeesh/pox/LICENSE` for full details. The custom files (`multi_switch_topo.py`, `flow_analyzer.py`) are project-specific additions.
