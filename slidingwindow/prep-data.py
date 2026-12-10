## IMPORTS ##
import argparse
import datetime
import subprocess
import os
import sys

parser = argparse.ArgumentParser(description="Prepare sliding-window PCAP data.")
parser.add_argument(
    "--n-threads",
    type=int,
    default=11,
    help="Maximum concurrent PCAP-to-CSV worker processes (default: 4)",
)
args = parser.parse_args()

# Inputs:
window_size = datetime.timedelta(minutes=30) # If a file does not perfectly align with the split size, drop data that it corresponds with
source_folder = "./data/PCAP/"
source_files = [
    ("Benign_Final", "BenignTraffic.pcap"),
    ("Benign_Final", "BenignTraffic1.pcap"),
    ("Benign_Final", "BenignTraffic2.pcap"),
    ("Benign_Final", "BenignTraffic3.pcap"),
    ("DDoS-ACK_Fragmentation", "DDoS-ACK_Fragmentation.pcap"),
    ("DDoS-HTTP_Flood", "DDoS-HTTP_Flood-.pcap"),
    ("DDoS-ICMP_Flood", "DDoS-ICMP_Flood.pcap"),
    ("DDoS-ICMP_Fragmentation", "DDoS-ICMP_Fragmentation.pcap"),
    ("DDoS-PSHACK_FLOOD", "DDoS-PSHACK_Flood.pcap"),
    ("DDoS-RSTFINFLOOD", "DDoS-RSTFINFlood.pcap"),
    ("DDoS-SlowLoris", "DDoS-SlowLoris.pcap"),
    ("DDoS-SynonymousIP_Flood", "DDoS-SynonymousIP_Flood.pcap"),
    ("DDoS-SYN_Flood", "DDoS-SYN_Flood.pcap"),
    ("DDoS-TCP_Flood", "DDoS-TCP_Flood.pcap"),
    ("DDoS-UDP_Flood", "DDoS-UDP_Flood.pcap"),
    ("DDoS-UDP_Fragmentation", "DDoS-UDP_Fragmentation.pcap"),
    ("DNS_Spoofing", "DNS_Spoofing.pcap"),
    ("DoS-HTTP_Flood", "DoS-HTTP_Flood.pcap"),
    ("DoS-HTTP_Flood", "DoS-HTTP_Flood1.pcap"),
    ("DoS-SYN_Flood", "DoS-SYN_Flood.pcap"),
    ("DoS-SYN_Flood", "DoS-SYN_Flood1.pcap"),
    ("DoS-SYN_Flood", "DoS-SYN_Flood2.pcap"),
    ("DoS-SYN_Flood", "DoS-SYN_Flood3.pcap"),
    ("DoS-TCP_Flood", "DoS-TCP_Flood.pcap"),
    ("DoS-TCP_Flood", "DoS-TCP_Flood1.pcap"),
    ("DoS-UDP_Flood", "DoS-UDP_Flood.pcap"),
    ("DoS-UDP_Flood", "DoS-UDP_Flood1.pcap"),
    ("Mirai-greeth_flood", "Mirai-greeth_flood.pcap"),
    ("Mirai-greeth_flood", "Mirai-greeth_flood1.pcap"),
    ("Mirai-greeth_flood", "Mirai-greeth_flood2.pcap"),
    ("Mirai-greeth_flood", "Mirai-greeth_flood3.pcap"),
    ("Mirai-greip_flood", "Mirai-greip_flood.pcap"),
    ("Mirai-greip_flood", "Mirai-greip_flood1.pcap"),
    ("Mirai-greip_flood", "Mirai-greip_flood2.pcap"),
    ("Mirai-greip_flood", "Mirai-greip_flood3.pcap"),
    ("Mirai-udpplain", "Mirai-udpplain.pcap"),
    ("Mirai-udpplain", "Mirai-udpplain1.pcap"),
    ("Mirai-udpplain", "Mirai-udpplain2.pcap"),
    ("Mirai-udpplain", "Mirai-udpplain3.pcap"),
    ("MITM-ArpSpoofing", "MITM-ArpSpoofing.pcap"),
    ("MITM-ArpSpoofing", "MITM-ArpSpoofing1.pcap"),
    ("Recon-HostDiscovery", "Recon-HostDiscovery.pcap"),
    ("Recon-OSScan", "Recon-OSScan.pcap"),
    ("Recon-PortScan", "Recon-PortScan.pcap"),
    ("VulnerabilityScan", "VulnerabilityScan.pcap")
]
output_folder = "./slidingwindow/output/"

print(f"Beginning conversion for {len(source_files)} files")
duration_seconds = window_size.seconds
for train_file in source_files:
    print("Converting " + train_file[1])

    # Set target folder
    source_file = source_folder + train_file[0] + "/" + train_file[1]
    target_folder = output_folder + train_file[0] + "/" + train_file[1][:-5]
    os.makedirs(target_folder, exist_ok=True)
    output_pcap_file = f"{target_folder}/{train_file[1][:-5]}.pcapng"
    completion_marker = os.path.join(target_folder, ".prep-data-complete")

    existing_files = sorted(os.listdir(target_folder))
    generated_pcaps = [
        filename for filename in existing_files
        if filename.lower().endswith((".pcap", ".pcapng"))
    ]
    existing_csvs = [
        filename for filename in existing_files
        if filename.lower().endswith((".pcap.csv", ".pcapng.csv"))
    ]
    completed_csvs = [
        filename for filename in existing_csvs
        if os.path.isfile(os.path.join(target_folder, filename))
        and os.path.getsize(os.path.join(target_folder, filename)) > 0
    ]

    if not generated_pcaps and os.path.isfile(completion_marker):
        print(f"Already converted; skipping {train_file[1]}")
        continue

    if not generated_pcaps and existing_csvs and len(completed_csvs) == len(existing_csvs):
        print(f"Already converted; skipping {train_file[1]}")
        with open(completion_marker, "w"):
            pass
        continue

    if not generated_pcaps:
        command = [
            "editcap",
            "-i",
            str(duration_seconds),
            source_file,
            output_pcap_file,
        ]
        print(" ".join(command))
        subprocess.run(command, check=True)
        generated_pcaps = sorted(
            filename for filename in os.listdir(target_folder)
            if filename.lower().endswith((".pcap", ".pcapng"))
        )
        if not generated_pcaps:
            raise RuntimeError(f"editcap did not generate any PCAP files for {source_file}")
    else:
        print(f"Resuming {train_file[1]} with {len(generated_pcaps)} pending PCAP files")

    pending_pcaps = []
    for generated_file in generated_pcaps:
        generated_file_path = os.path.join(target_folder, generated_file)
        generated_csv_path = generated_file_path + ".csv"
        if os.path.isfile(generated_csv_path) and os.path.getsize(generated_csv_path) > 0:
            os.remove(generated_file_path)
            continue
        pending_pcaps.append(generated_file_path)

    if pending_pcaps:
        command = [
            sys.executable,
            "./pcap2csv/Generating_dataset.py",
            *pending_pcaps,
            "--converted-csv-files-directory",
            output_folder,
            "--n-threads",
            str(args.n_threads),
        ]
        print(" ".join(command))
        subprocess.run(command, check=True)

        for generated_file_path in pending_pcaps:
            generated_csv_path = generated_file_path + ".csv"
            if os.path.isfile(generated_csv_path) and os.path.getsize(generated_csv_path) > 0:
                print(f"Created {generated_csv_path}")
            else:
                if os.path.exists(generated_csv_path):
                    os.remove(generated_csv_path)
                print(f"Empty capture deleted: {generated_file_path}")
            if os.path.exists(generated_file_path):
                os.remove(generated_file_path)

    remaining_pcaps = [
        filename for filename in os.listdir(target_folder)
        if filename.lower().endswith((".pcap", ".pcapng"))
    ]
    if not remaining_pcaps:
        with open(completion_marker, "w"):
            pass