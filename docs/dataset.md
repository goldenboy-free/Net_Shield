# Dataset — NSL-KDD

## Background

NSL-KDD is an improved version of the **KDD Cup 1999** dataset, published by the
Canadian Institute for Cybersecurity (CIC).  It addresses several critical problems
present in the original KDD 1999 data.

**Download**: https://www.unb.ca/cic/datasets/nsl.html

---

## Improvements Over KDD 1999

| Issue in KDD 1999 | How NSL-KDD Fixes It |
|-------------------|----------------------|
| ~78% duplicate records in train | Duplicates removed |
| Test set has different distribution | Proportional difficulty-level sampling |
| Enormous size (5M+ records) | Manageable size (~125 k train, ~22 k test) |
| All classifiers achieve near-100% | Harder, more realistic benchmarks |

---

## File Format

Both `KDDTrain+.txt` and `KDDTest+.txt` are **comma-separated text files with no header row**.

Each record has **42 columns**:

| Index | Name | Type | Description |
|-------|------|------|-------------|
| 0 | `duration` | numeric | Length (s) of the connection |
| 1 | `protocol_type` | categorical | `tcp`, `udp`, `icmp` |
| 2 | `service` | categorical | Network service on the destination (`http`, `ftp`, …) |
| 3 | `flag` | categorical | Normal/error status of the connection |
| 4 | `src_bytes` | numeric | Bytes sent from source to destination |
| 5 | `dst_bytes` | numeric | Bytes sent from destination to source |
| 6 | `land` | binary | 1 if source and destination are the same host/port |
| 7 | `wrong_fragment` | numeric | Number of wrong fragments |
| 8 | `urgent` | numeric | Number of urgent packets |
| … | *(content features 9–22)* | numeric | Hot indicators, login attempts, etc. |
| … | *(traffic features 23–31)* | numeric | Same-host / same-service connection statistics |
| … | *(host-based traffic 32–40)* | numeric | `dst_host_*` statistics |
| 41 | `label` | string | `normal` or attack category name |
| 42 | `difficulty_level` | numeric | Dropped before training |

---

## Label Distribution (Training Split)

| Category | Sub-classes | Approx. count |
|----------|-------------|---------------|
| Normal   | normal      | 67 343 |
| DoS      | neptune, back, land, pod, smurf, teardrop, … | 45 927 |
| Probe    | ipsweep, nmap, portsweep, satan, … | 11 656 |
| R2L      | ftp_write, guess_passwd, imap, multihop, … |  995 |
| U2R      | buffer_overflow, loadmodule, perl, rootkit |   52 |

> **Note**: U2R has very few samples — expect high false-negative rate for that class.

---

## Binary Label Mapping

NetShield-ML converts the multi-class label into binary for simplicity:

```
normal   →  0  (benign)
<any attack>  →  1  (attack)
```

To restore multi-class output, remove the binarisation step in `src/preprocess.py`
and update `src/evaluate.py` accordingly.

---

## Citation

```bibtex
@misc{nslkdd2009,
  author    = {Tavallaee, M. and Bagheri, E. and Lu, W. and Ghorbani, A.},
  title     = {A Detailed Analysis of the KDD Cup 99 Data Set},
  year      = {2009},
  booktitle = {Proceedings of IEEE Symposium on Computational Intelligence for Security and Defense Applications (CISDA)},
}
```
