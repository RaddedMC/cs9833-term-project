# cs9833-term-project
## James N. and Brodey M.

A probablistic few-shot learning method to detect compromised IoT devices within a local network.

## Dataset

## Sliding time window
- One of the hyperparameters in the ML is the sliding time window.
- This changes the timescale of the CSV entries.
- We used the CICIoT2023 dataset's example code to facilitate this.
- To replicate this yourself, be sure to have installed all of the dependencies in `requirements.txt`.
- Place the PCAP files you want to use for your dataset (we recommend NOT using all of them!) in `data/PCAP`, then updating the list in `pcap2csv/Generating_dataset.py`
- Also install `tcpdump` from https://www.tcpdump.org or through your package manager of choice
- Then, run `pcap2csv/Generating_dataset.py`

### Download
We used the CICIoT2023 dataset
https://www.unb.ca/cic/datasets/iotdataset-2023.html

- Direct download (full .PCAP, 243.5 GB)
    - https://cicresearch.ca/IOTDataset/CIC_IOT_Dataset2023/download.php?file=PCAP%2FPCAP.zip
    - Unzip and place this in `/.data/PCAP/`
    - Don't make the mistake we did. Don't download this.

- Direct download (full .CSV, 1.43 GB)
    - https://cicresearch.ca/IOTDataset/CIC_IOT_Dataset2023/download.php?file=CSV%2FCSV.zip
    - Unzip and place this in `/.data/CSV/`

- Direct download (merged .CSV, 1.6 GB)
    - All attack types are contained within one file
    - https://cicresearch.ca/IOTDataset/CIC_IOT_Dataset2023/download.php?file=CSV%2FMERGED_CSV.zip
    - Unzip and place this in `/.data/MERGED_CSV/`
    - Features:
        - Header_Length, Protocol type, Time_To_Live, Rate, fin_flag_number, syn_flag_number, rst_flag_number, psh_flag_number, ack_flag_number, ece_flag_number, cwr_flag_number, ack_count, syn_count, fin_count, rst_count, HTTP, HTTPS, DNS, Telnet, SMTP, SSH, IRC, TCP, UDP, DHCP, ARP, ICMP, IPv, LLC, Tot_sum, Min, Max, AVG, Std, Tot_size, IAT, Number, Variance, Label

- Example Jupyter notebook
https://cicresearch.ca/IOTDataset/CIC_IOT_Dataset2023/download.php?file=example%2Fexample.ipynb

## Experiments

1. Run `notebook/train1-benign_icmpflood.ipynb` to perform the first experiment; Logistic Regression on benign vs the complete ICMP flood data (~8 GB free system RAM needed)
2. Run `notebook/train2-many_logreg.ipynb` to perform the second experiment; Logistic Regression on several different types of data (~10 GB free system RAM needed)
3. Run `notebook/train3-many_logreg_binary.ipynb` to perform the third experiment; Logistic Regression on several different types of data, but only by classifying between benign and malicious (~10 GB free system RAM needed)
4. Run `notebook/train4-full_logreg_binary.ipynb` to perform the fourth experiment; Logistic Regression on all of the data, but only by classifying between benign and malicious (~60 GB free system RAM needed)
    - Part of this insane memory requirement is due to variables not being deleted when they are no longer in use. That's on us!