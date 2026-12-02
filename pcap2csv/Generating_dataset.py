from Feature_extraction import Feature_extraction
import time
import warnings
warnings.filterwarnings('ignore')
import os
from tqdm import tqdm
from multiprocessing import Process
import numpy as np
import pandas as pd

if __name__ == '__main__':

    start = time.time()
    print("========== CIC IoT feature extraction ==========")
    
    pcapfiles = [
        '../data/PCAP/Benign_Final/BenignTraffic.pcap',
        '../data/PCAP/Benign_Final/BenignTraffic1.pcap',
        '../data/PCAP/Benign_Final/BenignTraffic2.pcap',
        '../data/PCAP/Benign_Final/BenignTraffic3.pcap',
        '../data/PCAP/DDoS-ICMP_Flood/DDoS-ICMP_Flood.pcap',
        '../data/PCAP/DDoS-ICMP_Flood/DDoS-ICMP_Flood1.pcap',
        '../data/PCAP/DDoS-HTTP_Flood/DDoS-HTTP_Flood-.pcap',
        '../data/PCAP/DDoS-TCP_Flood/DDoS-TCP_Flood4.pcap',
        '../data/PCAP/DDoS-TCP_Flood/DDoS-TCP_Flood7.pcap',
        '../data/PCAP/DDoS-ICMP_Fragmentation/DDoS-ICMP_Fragmentation15.pcap',
        '../data/PCAP/DDoS-ICMP_Fragmentation/DDoS-ICMP_Fragmentation8.pcap',
        '../data/PCAP/DDoS-UDP_Flood/DDoS-UDP_Flood4.pcap',
        '../data/PCAP/DDoS-UDP_Flood/DDoS-UDP_Flood8.pcap',
        '../data/PCAP/DDoS-SYN_Flood/DDoS-SYN_Flood3.pcap',
        '../data/PCAP/DDoS-SYN_Flood/DDoS-SYN_Flood10.pcap',
        '../data/PCAP/DDoS-PSHACK_Flood/DDoS-PSHACK_Flood12.pcap',
        '../data/PCAP/DDoS-PSHACK_Flood/DDoS-PSHACK_Flood1.pcap',
        '../data/PCAP/DDoS-RSTFINFlood/DDoS-RSTFINFlood2.pcap',
        '../data/PCAP/DDoS-RSTFINFlood/DDoS-RSTFINFlood14.pcap',
        '../data/PCAP/DDoS-SynonymousIP_Flood/DDoS-SynonymousIP_Flood8.pcap',
        '../data/PCAP/DDoS-SynonymousIP_Flood/DDoS-SynonymousIP_Flood5.pcap',
        '../data/PCAP/DDoS-UDP_Fragmentation/DDoS-UDP_Fragmentation7.pcap',
        '../data/PCAP/DDoS-UDP_Fragmentation/DDoS-UDP_Fragmentation11.pcap',
        '../data/PCAP/DDoS-ACK_Fragmentation/DDoS-ACK_Fragmentation5.pcap',
        '../data/PCAP/DDoS-ACK_Fragmentation/DDoS-ACK_Fragmentation9.pcap',
        '../data/PCAP/DDoS-SlowLoris/DDoS-SlowLoris.pcap',
    ]
    subfiles_size = 10 # MB
    split_directory = 'split_temp/'
    destination_directory = 'output/'
    converted_csv_files_directory = 'csv_files/'
    n_threads = 8 # TODO: UPDATE THIS FOR 
    
    address = "./"
    
    for i in range(len(pcapfiles)):
        lstart = time.time()
        pcap_file = pcapfiles[i]
        print(pcap_file)
        print(">>>> 1. splitting the .pcap file.")
        os.system('tcpdump -r '+ pcap_file +' -w ' + split_directory + 'split_temp -C ' + str(subfiles_size))
        subfiles = os.listdir(split_directory)
        print(">>>> 2. Converting (sub) .pcap files to .csv files.")
        processes = []
        errors = 0
        
        subfiles_threadlist = np.array_split(subfiles, (len(subfiles)/n_threads)+1)
        for f_list in tqdm(subfiles_threadlist):
            n_processes = min(len(f_list), n_threads)
            assert n_threads >= n_processes
            assert n_threads >= len(f_list)
            processes = []
            for i in range(n_processes):
                fe = Feature_extraction()
                f = f_list[i]
                subpcap_file = split_directory + f
                p = Process(target=fe.pcap_evaluation, args=(subpcap_file,destination_directory + f.split('.')[0]))
                p.start()
                processes.append(p)
            for p in processes:
                p.join()
        print('The length of subfiles : ', len(subfiles))
        print('The length of destination directory : ', len(os.listdir(destination_directory)))
     #   assert len(subfiles)==len(os.listdir(destination_directory))
        print(">>>> 3. Removing (sub) .pcap files.")
        for sf in subfiles:
            os.remove(split_directory + sf)

        print(">>>> 4. Merging (sub) .csv files (summary).")
        
        csv_subfiles = os.listdir(destination_directory)
        mode = 'w'
        for f in tqdm(csv_subfiles):
            try:
                d = pd.read_csv(destination_directory + f)
                d.to_csv(pcap_file + '.csv', header=mode=='w', index=False, mode=mode)
                mode='a'
            except:
                pass

        print(">>>> 5. Removing (sub) .csv files.")
        for cf in tqdm(csv_subfiles):
            os.remove(destination_directory + cf)
        print(f'done! ({pcap_file})(' + str(round(time.time()-lstart, 2))+ 's),  total_errors= '+str(errors))
        
    end = time.time()
    print(f'Elapsed Time = {(end-start)}s')
    
    
    
