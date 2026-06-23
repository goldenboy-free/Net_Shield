# Limitations

This document catalogues the known limitations of NetShield-ML to set
realistic expectations for production deployment.

---

## 1. Dataset Age & Coverage

| Issue | Impact |
|-------|--------|
| NSL-KDD is based on 1998 DARPA traffic | Modern attack patterns (e.g. encrypted C2, lateral movement, ransomware) are **not represented** |
| Synthetic lab traffic | Does not reflect real-world enterprise network complexity |
| Only four attack categories | Many modern attack classes (DDoS amplification, web exploits, supply-chain attacks) are absent |

**Mitigation**: Replace or augment training data with CICIDS-2017/2018, UNSW-NB15, or your own PCAP captures.

---

## 2. Live Sniffer Feature Gap

The live sniffer (`src/live_sniffer.py`) derives a **best-effort approximation** of
the 41 KDD features from raw IP/TCP/UDP packets.

Features that **cannot** be extracted from raw packets alone:

- `service` — requires deep-packet inspection or port-to-service mapping
- `flag` (KDD connection state) — requires connection tracking across packets
- All content-based features (`hot`, `num_failed_logins`, `root_shell`, etc.)
- All `dst_bytes` — payload directionality requires connection state

As a result, live sniffer accuracy will be **lower** than offline test-set accuracy.

---

## 3. Binary-Only Classification

The model is trained for **binary detection** (normal vs. attack).
It cannot distinguish between DoS, Probe, R2L, and U2R without retraining with
multi-class labels.

---

## 4. No Concept Drift Handling

The model is a static snapshot. Network traffic distributions evolve over time.
Without periodic retraining, performance will degrade as:
- New services are deployed
- Traffic patterns shift
- New attack variants emerge

**Mitigation**: Schedule periodic retraining or integrate online learning.

---

## 5. Class Imbalance — U2R

User-to-Root (U2R) attacks have only ~52 training samples.
Even with `class_weight='balanced'`, recall for this class is likely to be low.

---

## 6. No Encryption Awareness

The system operates on network flow-level features. **Encrypted traffic** (TLS/HTTPS)
hides payload content, making content-based features unavailable.

---

## 7. Single-Node Only

NetShield-ML is designed for a single-machine research prototype. It does not support:
- Distributed/multi-sensor deployment
- Real-time alert forwarding (SIEM integration)
- Persistent connection-state tracking across sniffing sessions

---

## 8. Privilege Requirements

Live sniffing requires **Administrator (Windows) or root (Linux/macOS)** privileges
to open raw sockets via Scapy. This is a hard OS-level constraint.

---

## Summary

| Limitation | Severity | Workaround |
|------------|----------|------------|
| Outdated dataset | High | Retrain on modern datasets |
| Live feature gap | Medium | Add connection tracking / DPI |
| No drift handling | Medium | Scheduled retraining |
| U2R class imbalance | Medium | Oversample / synthetic data |
| Binary-only | Low | Enable multi-class mode in config |
| Encrypted traffic | High | TLS metadata / JA3 fingerprinting |
| Single-node | Low | N/A for research use |
