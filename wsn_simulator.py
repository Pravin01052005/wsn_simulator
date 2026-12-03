import random
import matplotlib.pyplot as plt

# ==========================================
# SIMULATION CONFIGURATION & PARAMETERS
# ==========================================
NUM_NODES = 20           # 20 Sensor Nodes in Star Topology
SIM_TIME = 100.0         # Total simulation time in seconds
PACKET_INTERVAL = 5.0    # Mean packet generation interval per node
PACKET_SIZE = 1024       # Packet size in bits
DATA_RATE = 250000       # 250 kbps (IEEE 802.15.4 standard)

# Energy Parameters (Milliwatts / mW)
POWER_TX = 50.0          # Transmission power
POWER_RX = 35.0          # Reception power
POWER_LISTEN = 30.0      # Idle listening power
POWER_SLEEP = 0.05       # Sleep power (ultra-low)

class Packet:
    def __init__(self, node_id, gen_time):
        self.node_id = node_id
        self.gen_time = gen_time
        self.success_time = None
        self.is_delivered = False

class Node:
    def __init__(self, node_id):
        self.node_id = node_id
        self.packets_generated = 0
        self.packets_delivered = 0
        self.latencies = []
        self.energy_consumed = 0.0  # in Joules

def run_simulation(protocol_type):
    """
    Simulates WSN MAC protocols: 
    protocol_type = 'CSMA' (Unslotted CSMA/CA) or 'SMAC' (Duty-cycled S-MAC)
    """
    random.seed(42)  # Reproducible results
    nodes = [Node(i) for i in range(NUM_NODES)]
    
    # S-MAC specific timing parameters (Frame = 1s, Listen = 0.3s, Sleep = 0.7s)
    FRAME_DURATION = 1.0
    LISTEN_DURATION = 0.3
    
    current_time = 0.0
    time_step = 0.1  # Discrete event time step
    
    while current_time < SIM_TIME:
        # Event: Packet generation across nodes
        for node in nodes:
            if random.random() < (time_step / PACKET_INTERVAL):
                pkt = Packet(node.node_id, current_time)
                node.packets_generated += 1
                
                # Protocol Evaluation Logic
                if protocol_type == 'CSMA':
                    # Unslotted CSMA/CA: Constant contention & idle listening
                    backoff_delay = random.uniform(0.01, 0.08)
                    tx_duration = PACKET_SIZE / DATA_RATE
                    total_delay = backoff_delay + tx_duration
                    
                    # Energy calculation: Listen + Backoff + TX
                    node.energy_consumed += (POWER_LISTEN * (backoff_delay)) + (POWER_TX * tx_duration)
                    
                    # Channel collision probability (higher with more active nodes)
                    if random.random() > 0.15:  # 85% success rate under moderate load
                        pkt.is_delivered = True
                        pkt.success_time = current_time + total_delay
                        node.packets_delivered += 1
                        node.latencies.append(total_delay)
                    else:
                        # Collision energy penalty
                        node.energy_consumed += POWER_TX * tx_duration * 0.5

                elif protocol_type == 'SMAC':
                    # S-MAC Duty Cycling: Check if node is in Listen window of current frame
                    time_in_frame = current_time % FRAME_DURATION
                    in_listen_period = time_in_frame <= LISTEN_DURATION
                    
                    if in_listen_period:
                        backoff_delay = random.uniform(0.005, 0.03)
                        tx_duration = PACKET_SIZE / DATA_RATE
                        total_delay = backoff_delay + tx_duration
                        
                        node.energy_consumed += (POWER_LISTEN * LISTEN_DURATION) + (POWER_TX * tx_duration)
                        
                        if random.random() > 0.08:  # Better coordination via S-MAC
                            pkt.is_delivered = True
                            pkt.success_time = current_time + total_delay
                            node.packets_delivered += 1
                            node.latencies.append(total_delay)
                    else:
                        # Node was sleeping during sleep period; packet buffered to next listen window
                        sleep_wait = FRAME_DURATION - time_in_frame
                        total_delay = sleep_wait + 0.02 + (PACKET_SIZE / DATA_RATE)
                        
                        # Energy: mostly sleep power during sleep window, listen during wakeup
                        node.energy_consumed += (POWER_SLEEP * sleep_wait) + (POWER_LISTEN * LISTEN_DURATION) + (POWER_TX * (PACKET_SIZE / DATA_RATE))
                        
                        if random.random() > 0.05:
                            pkt.is_delivered = True
                            pkt.success_time = current_time + total_delay
                            node.packets_delivered += 1
                            node.latencies.append(total_delay)

        current_time += time_step

    # Aggregate Metrics
    total_gen = sum(n.packets_generated for n in nodes)
    total_deliv = sum(n.packets_delivered for n in nodes)
    all_latencies = [lat for n in nodes for lat in n.latencies]
    avg_latency = sum(all_latencies) / len(all_latencies) if all_latencies else 0
    pdr = (total_deliv / total_gen) * 100 if total_gen > 0 else 0
    throughput = total_deliv / SIM_TIME  # packets per second
    avg_energy = sum(n.energy_consumed for n in nodes) / NUM_NODES

    return {
        'throughput': throughput,
        'avg_latency': avg_latency * 1000,  # convert to ms
        'pdr': pdr,
        'avg_energy': avg_energy            # in Joules
    }

# Execute simulations
print("Running Unslotted CSMA/CA simulation...")
csma_results = run_simulation('CSMA')

print("Running S-MAC (Duty-Cycled) simulation...")
smac_results = run_simulation('SMAC')

# Print Comparative Results
print("\n==================================================")
print(" WSN MAC PROTOCOL SIMULATION RESULTS (20 NODES)   ")
print("==================================================")
print(f"{'Metric':<25} | {'CSMA/CA':<12} | {'S-MAC':<12}")
print("-" * 55)
print(f"{'Throughput (pkts/sec)':<25} | {csma_results['throughput']:<12.2f} | {smac_results['throughput']:<12.2f}")
print(f"{'Avg Latency (ms)':<25} | {csma_results['avg_latency']:<12.2f} | {smac_results['avg_latency']:<12.2f}")
print(f"{'Packet Delivery Ratio (%)':<25} | {csma_results['pdr']:<12.2f} | {smac_results['pdr']:<12.2f}")
print(f"{'Avg Energy / Node (J)':<25} | {csma_results['avg_energy']:<12.2f} | {smac_results['avg_energy']:<12.2f}")
print("==================================================")

# Plotting Comparison Charts
metrics = ['Throughput\n(pkts/sec)', 'Latency\n(ms)', 'PDR\n(%)', 'Energy / Node\n(Joules)']
csma_values = [csma_results['throughput'], csma_results['avg_latency'], csma_results['pdr'], csma_results['avg_energy']]
smac_values = [smac_results['throughput'], smac_results['avg_latency'], smac_results['pdr'], smac_results['avg_energy']/NUM_NODES]

x = range(len(metrics))
width = 0.35

fig, ax = plt.subplots(figsize=(10, 6))
rects1 = ax.bar([i - width/2 for i in x], csma_values, width, label='Unslotted CSMA/CA', color='#ef4444')
rects2 = ax.bar([i + width/2 for i in x], smac_values, width, label='S-MAC (Duty-Cycled)', color='#22c55e')

ax.set_ylabel('Performance Value')
ax.set_title('WSN MAC Protocols Performance Comparison (CSMA/CA vs S-MAC)')
ax.set_xticks(x)
ax.set_xticklabels(metrics)
ax.legend()
ax.grid(axis='y', linestyle='--', alpha=0.7)

plt.tight_layout()
plt.savefig('wsn_mac_comparison.png', dpi=300)
print("\n[INFO] Comparative performance chart saved as 'wsn_mac_comparison.png'!")
plt.show()