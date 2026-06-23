import time
import joblib
import pandas as pd
from collections import defaultdict, deque
from scapy.all import sniff, IP, TCP, UDP

from src.config import MODEL_PATH, SCALER_PATH


# ── Feature constants ─────────────────────────────────────────────────────────
FEATURE_COLS = [
    "duration", "protocol_type", "service", "flag",
    "src_bytes", "dst_bytes", "land", "wrong_fragment", "urgent",
    "hot", "num_failed_logins", "logged_in", "num_compromised",
    "root_shell", "su_attempted", "num_root", "num_file_creations",
    "num_shells", "num_access_files", "num_outbound_cmds",
    "is_host_login", "is_guest_login", "count", "srv_count",
    "serror_rate", "srv_serror_rate", "rerror_rate", "srv_rerror_rate",
    "same_srv_rate", "diff_srv_rate", "srv_diff_host_rate",
    "dst_host_count", "dst_host_srv_count", "dst_host_same_srv_rate",
    "dst_host_diff_srv_rate", "dst_host_same_src_port_rate",
    "dst_host_srv_diff_host_rate", "dst_host_serror_rate",
    "dst_host_srv_serror_rate", "dst_host_rerror_rate",
    "dst_host_srv_rerror_rate",
]

PROTO_MAP = {6: "tcp", 17: "udp", 1: "icmp"}


# ── Packet feature extraction ─────────────────────────────────────────────────

def extract_basic_features(packet):
    features = {
        "protocol": "other",
        "src_ip":   None,
        "dst_ip":   None,
        "src_port": None,
        "dst_port": None,
        "packet_size": len(packet),
    }
    if IP in packet:
        features["src_ip"]   = packet[IP].src
        features["dst_ip"]   = packet[IP].dst
        features["protocol"] = PROTO_MAP.get(packet[IP].proto, "other")
    if TCP in packet:
        features["src_port"] = packet[TCP].sport
        features["dst_port"] = packet[TCP].dport
    elif UDP in packet:
        features["src_port"] = packet[UDP].sport
        features["dst_port"] = packet[UDP].dport
    return features


# ── Packet window → KDD feature vector ───────────────────────────────────────

class PacketWindow:
    """Accumulates N packets and builds an approximation of the 41 KDD features."""

    def __init__(self, window_size=100):
        self.window_size = window_size
        self.packets     = deque(maxlen=window_size)
        self.start_time  = time.time()

    def add(self, pkt):
        self.packets.append(pkt)

    def is_ready(self):
        return len(self.packets) >= self.window_size

    def build_vector(self):
        pkts = list(self.packets)
        n    = len(pkts)

        src_bytes  = sum(len(p) for p in pkts if IP in p)
        syn_count  = sum(1 for p in pkts if TCP in p and p[TCP].flags & 0x02)
        rst_count  = sum(1 for p in pkts if TCP in p and p[TCP].flags & 0x04)
        dst_hosts  = {p[IP].dst for p in pkts if IP in p}
        dst_ports  = ({p[TCP].dport for p in pkts if TCP in p} |
                      {p[UDP].dport for p in pkts if UDP in p})

        proto_counts = defaultdict(int)
        for p in pkts:
            if IP in p:
                proto_counts[PROTO_MAP.get(p[IP].proto, "other")] += 1
        dominant_proto = max(proto_counts, key=proto_counts.get) if proto_counts else "tcp"
        proto_int = {"tcp": 2, "udp": 3, "icmp": 0}.get(dominant_proto, 2)

        vec = {col: 0 for col in FEATURE_COLS}
        vec.update({
            "duration":             time.time() - self.start_time,
            "protocol_type":        proto_int,
            "src_bytes":            src_bytes,
            "count":                n,
            "serror_rate":          syn_count / n if n else 0.0,
            "rerror_rate":          rst_count / n if n else 0.0,
            "diff_srv_rate":        len(dst_ports) / n if n else 0.0,
            "dst_host_count":       len(dst_hosts),
            "dst_host_serror_rate": syn_count / n if n else 0.0,
            "dst_host_rerror_rate": rst_count / n if n else 0.0,
        })
        self.start_time = time.time()
        return pd.DataFrame([vec])[FEATURE_COLS]


# ── Sniffer with ML classification ───────────────────────────────────────────

def start_sniffer(interface=None, window_size=100):
    print(f"Loading model from {MODEL_PATH} ...")
    model  = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)

    pw = PacketWindow(window_size=window_size)

    def handle_packet(packet):
        features = extract_basic_features(packet)
        print(
            f"[PACKET] {features['protocol']} "
            f"{features['src_ip']}:{features['src_port']} -> "
            f"{features['dst_ip']}:{features['dst_port']} "
            f"size={features['packet_size']}"
        )

        pw.add(packet)
        if pw.is_ready():
            vec    = pw.build_vector()
            scaled = scaler.transform(vec)
            pred   = model.predict(scaled)[0]
            conf   = model.predict_proba(scaled).max()
            verdict = "ATTACK" if pred == 1 else "Normal"
            print(f"  >>> [{verdict}] confidence={conf:.3f} (window={window_size} pkts)")

    print(f"Starting sniffer on interface: {interface or 'default'}")
    print("Press Ctrl+C to stop.\n")
    sniff(iface=interface, prn=handle_packet, store=False)


if __name__ == "__main__":
    start_sniffer()