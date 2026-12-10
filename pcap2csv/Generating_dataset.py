from Feature_extraction import Feature_extraction
import argparse
import time
import warnings
warnings.filterwarnings('ignore')
import os
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from tqdm import tqdm
import pandas as pd


def _extract_features(subpcap_file, csv_file_prefix):
    return Feature_extraction().pcap_evaluation(subpcap_file, csv_file_prefix)


def _process_pcap(
    pcap_file,
    subfiles_size,
    split_directory,
    destination_directory,
    converted_csv_files_directory,
    n_threads,
    parallelize_subfiles,
):
    lstart = time.time()
    print(pcap_file)
    print(">>>> 1. splitting the .pcap file.")
    os.makedirs(destination_directory, exist_ok=True)
    errors = 0

    os.makedirs(split_directory, exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix='pcap2csv-csv-',
        dir=destination_directory,
    ) as temp_csv_directory:
        with tempfile.TemporaryDirectory(
            prefix='pcap2csv-',
            dir=split_directory,
        ) as temp_split_directory:
            normalized_pcap_file = os.path.join(temp_split_directory, 'input.pcap')
            subprocess.run(
                ['editcap', '-F', 'pcap', pcap_file, normalized_pcap_file],
                check=True,
            )
            split_files_directory = os.path.join(temp_split_directory, 'split_files')
            os.mkdir(split_files_directory)
            split_file_prefix = os.path.join(split_files_directory, 'split_temp')
            subprocess.run(
                ['tcpdump', '-r', normalized_pcap_file, '-w', split_file_prefix, '-C', str(subfiles_size)],
                check=True,
            )
            subfiles = os.listdir(split_files_directory)
            print(f">>>> 2. Converting (sub) .pcap files to .csv files: {pcap_file}")
            subpcap_files = [os.path.join(split_files_directory, f) for f in subfiles]
            csv_file_prefixes = [
                os.path.join(temp_csv_directory, f.split('.')[0]) for f in subfiles
            ]
            if parallelize_subfiles and len(subfiles) > 1:
                with ProcessPoolExecutor(max_workers=min(n_threads, len(subfiles))) as executor:
                    feature_results = list(tqdm(
                        executor.map(_extract_features, subpcap_files, csv_file_prefixes),
                        total=len(subfiles),
                    ))
            else:
                feature_results = [
                    _extract_features(subpcap_file, csv_file_prefix)
                    for subpcap_file, csv_file_prefix in zip(subpcap_files, csv_file_prefixes)
                ]

        print('The length of subfiles : ', len(subfiles))
        csv_subfiles = sorted(os.listdir(temp_csv_directory))
        print('The length of destination directory : ', len(csv_subfiles))
        print(">>>> 3. Temporary split PCAP files removed.")

        expected_csv_count = sum(feature_results)
        if len(csv_subfiles) != expected_csv_count:
            raise RuntimeError(
                f"Expected {expected_csv_count} feature CSV files for {pcap_file}, "
                f"found {len(csv_subfiles)}"
            )

        if csv_subfiles:
            print(f">>>> 4. Merging (sub) .csv files (summary): {pcap_file}")
            output_csv = pcap_file + '.csv'
            output_directory = os.path.dirname(os.path.abspath(output_csv))
            temp_output_fd, temp_output_csv = tempfile.mkstemp(
                prefix='.pcap2csv-',
                suffix='.csv',
                dir=output_directory,
            )
            os.close(temp_output_fd)
            try:
                mode = 'w'
                for csv_subfile in tqdm(csv_subfiles):
                    frame = pd.read_csv(os.path.join(temp_csv_directory, csv_subfile))
                    frame.to_csv(
                        temp_output_csv,
                        header=mode == 'w',
                        index=False,
                        mode=mode,
                    )
                    mode = 'a'
                os.replace(temp_output_csv, output_csv)
            finally:
                if os.path.exists(temp_output_csv):
                    os.remove(temp_output_csv)
        else:
            print(f"Empty capture found; deleting {pcap_file}.")
            os.remove(pcap_file)

        print(">>>> 5. Temporary feature CSV files removed.")
    print(f'done! ({pcap_file})(' + str(round(time.time()-lstart, 2))+ 's),  total_errors= '+str(errors))


if __name__ == '__main__':

    parser = argparse.ArgumentParser(description='Extract CIC IoT features from PCAP files.')
    parser.add_argument('pcapfiles', nargs='+', help='PCAP files to process')
    parser.add_argument('--subfiles-size', type=int, default=10, help='Split size in MB (default: 10)')
    parser.add_argument(
        '--split-directory',
        default=tempfile.gettempdir(),
        help='Parent directory for temporary split PCAP files (default: system temp directory)',
    )
    parser.add_argument(
        '--destination-directory',
        default='./output',
        help='Parent directory for temporary output CSV files',
    )
    parser.add_argument('--converted-csv-files-directory', default='./csv_files', help='Converted CSV files directory')
    parser.add_argument('--n-threads', type=int, default=32, help='Maximum concurrent worker processes (default: 32)')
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

    if len(pcapfiles) == 1:
        _process_pcap(
            pcapfiles[0],
            subfiles_size,
            split_directory,
            destination_directory,
            converted_csv_files_directory,
            n_threads,
            parallelize_subfiles=True,
        )
    else:
        with ProcessPoolExecutor(max_workers=min(n_threads, len(pcapfiles))) as executor:
            futures = [
                executor.submit(
                    _process_pcap,
                    pcap_file,
                    subfiles_size,
                    split_directory,
                    destination_directory,
                    converted_csv_files_directory,
                    1,
                    parallelize_subfiles=False,
                )
                for pcap_file in pcapfiles
            ]
            for future in tqdm(as_completed(futures), total=len(futures), desc='Captures'):
                future.result()

    end = time.time()
    print(f'Elapsed Time = {(end-start)}s')