## IMPORTS ##
import datetime
import subprocess
import os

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
command_string = "editcap -i "

print(f"Beginning conversion for {len(source_files)} files")
duration_seconds = window_size.seconds
for train_file in source_files:
    print("Converting " + train_file[1])
    
    # Make a folder if one doesn't exist already
    os.mkdir(output_folder + train_file[0])
    # Make a subfolder for the specific file
    os.mkdir(output_folder + train_file[0] + "/" + train_file[1][:-5])
    
    # Set target folder
    source_file = source_folder + train_file[0] + "/" + train_file[1]
    target_folder = output_folder + train_file[0] + "/" + train_file[1][:-5]
    
    # Run editcap
    script = f'{command_string} {duration_seconds} "{source_file}" "{target_folder}/{train_file[1][:-5]}.pcapng"'
    print(script)
    subprocess.Popen(script)