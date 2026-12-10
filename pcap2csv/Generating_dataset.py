from Feature_extraction import Feature_extraction
import argparse
import time
import warnings
warnings.filterwarnings('ignore')
import os
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor
from tqdm import tqdm
import pandas as pd


def _extract_features(subpcap_file, csv_file_prefix):
    Feature_extraction().pcap_evaluation(subpcap_file, csv_file_prefix)


if __name__ == '__main__':

    parser = argparse.ArgumentParser(description='Extract CIC IoT features from PCAP files.')
    parser.add_argument('pcapfiles', nargs='+', help='PCAP files to process')
    parser.add_argument('--subfiles-size', type=int, default=10, help='Split size in MB (default: 10)')
    parser.add_argument(
        '--split-directory',
        default=tempfile.gettempdir(),
        help='Parent directory for temporary split PCAP files (default: system temp directory)',
    )
    parser.add_argument('--destination-directory', default='./output', help='Temporary output CSV directory')
    parser.add_argument('--converted-csv-files-directory', default='./csv_files', help='Converted CSV files directory')
    parser.add_argument('--n-threads', type=int, default=4, help='Maximum concurrent worker processes (default: 4)')
    args = parser.parse_args()
    if args.n_threads < 1:
        parser.error('--n-threads must be at least 1')

    start = time.time()
    print("========== CIC IoT feature extraction ==========")

    pcapfiles = args.pcapfiles
    subfiles_size = args.subfiles_size
    split_directory = args.split_directory
    destination_directory = args.destination_directory
    converted_csv_files_directory = args.converted_csv_files_directory
    n_threads = args.n_threads

    address = "./"
    
    for i in range(len(pcapfiles)):
        lstart = time.time()
        pcap_file = pcapfiles[i]
        print(pcap_file)
        print(">>>> 1. splitting the .pcap file.")
        os.makedirs(destination_directory, exist_ok=True)
        errors = 0

        os.makedirs(split_directory, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='pcap2csv-', dir=split_directory) as temp_split_directory:
            split_file_prefix = os.path.join(temp_split_directory, 'split_temp')
            subprocess.run(
                ['tcpdump', '-r', pcap_file, '-w', split_file_prefix, '-C', str(subfiles_size)],
                check=True,
            )
            subfiles = os.listdir(temp_split_directory)
            print(">>>> 2. Converting (sub) .pcap files to .csv files.")
            if subfiles:
                subpcap_files = [os.path.join(temp_split_directory, f) for f in subfiles]
                csv_file_prefixes = [
                    os.path.join(destination_directory, f.split('.')[0]) for f in subfiles
                ]
                with ProcessPoolExecutor(max_workers=min(n_threads, len(subfiles))) as executor:
                    list(tqdm(
                        executor.map(_extract_features, subpcap_files, csv_file_prefixes),
                        total=len(subfiles),
                    ))

        print('The length of subfiles : ', len(subfiles))
        print('The length of destination directory : ', len(os.listdir(destination_directory)))
        print(">>>> 3. Temporary split PCAP files removed.")

        print(">>>> 4. Merging (sub) .csv files (summary).")
        
        csv_subfiles = os.listdir(destination_directory)
        mode = 'w'
        for f in tqdm(csv_subfiles):
            try:
                d = pd.read_csv(os.path.join(destination_directory, f))
                d.to_csv(pcap_file + '.csv', header=mode=='w', index=False, mode=mode)
                mode='a'
            except:
                pass

        print(">>>> 5. Removing (sub) .csv files.")
        for cf in tqdm(csv_subfiles):
            os.remove(os.path.join(destination_directory, cf))
        print(f'done! ({pcap_file})(' + str(round(time.time()-lstart, 2))+ 's),  total_errors= '+str(errors))
        
    end = time.time()
    print(f'Elapsed Time = {(end-start)}s')