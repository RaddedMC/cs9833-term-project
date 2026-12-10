# cs9833-term-project
## James N. and Brodey M.

A probablistic learning method to detect compromised IoT devices within a local network.

## Sliding time window
We use a **sliding time window** approach as a hyperparameter to tune. This changes how flows are generated and more accurately represents how an IDS would be implemented in production.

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
    - Features:
        - Header_Length, Protocol type, Time_To_Live, Rate, fin_flag_number, syn_flag_number, rst_flag_number, psh_flag_number, ack_flag_number, ece_flag_number, cwr_flag_number, ack_count, syn_count, fin_count, rst_count, HTTP, HTTPS, DNS, Telnet, SMTP, SSH, IRC, TCP, UDP, DHCP, ARP, ICMP, IPv, LLC, Tot_sum, Min, Max, AVG, Std, Tot_size, IAT, Number, Variance, Label

## Requirements
- A GPU compatible with PyTorch
- Everything in `requirements.txt`
    - We recommend creating a python `.venv` file.
    - We ran some training using older, unsupported Pascal Nvidia GPUs. If you have issues with the Torch dependency on newer GPUs, be sure to skip the dedicated `"torch==2.14.*"` install line
- Wireshark (`editcap` tool needed for applying the sliding window)
- `tcpdump` is a required dependency to convert PCAP to CSV, install it through your package manager of choice
- CICIoT2023 dataset
    - All of `CSV`
    - Portions of `PCAP`, see the file list in `slidingwindow/prep-data.py`
        - Total data size is ~73 GB
- A whackload of system RAM if you dare to run Experiment 4, we wouldn't recommend it

## Experiments

1. Run `notebook/train1-benign_icmpflood.ipynb` to perform the first experiment; Logistic Regression on benign vs the complete ICMP flood data (~8 GB free system RAM needed)
2. Run `notebook/train2-many_logreg.ipynb` to perform the second experiment; Logistic Regression on several different types of data (~10 GB free system RAM needed)
3. Run `notebook/train3-many_logreg_binary.ipynb` to perform the third experiment; Logistic Regression on several different types of data, but only by classifying between benign and malicious (~10 GB free system RAM needed)
4. Run `notebook/train4-full_logreg_binary.ipynb` to perform the fourth experiment; Logistic Regression on all of the data, but only by classifying between benign and malicious (~60 GB free system RAM needed)
    - Part of this insane memory requirement is due to variables not being deleted when they are no longer in use. That's on us!
5. Run `notebook/train5-custom_logreg_binary.ipynb` to perform the fifth experiment; Logistic regression on the custom list of data which we will use for the sliding window experiment (~10 GB free system RAM needed)
6. Run `slidingwindow/prep-data.py` to prepare the sliding window data. This takes a while!
    - Use the `window_size` option to select your window size. We chose 5, 15, and 30 minutes.
7. Run `notebook/train6-sliding_window.ipynb` to perform training from the generated sliding window .CSV data. It uses chunked CSV reads and a temporary disk-backed cache to keep RAM use low, so ensure sufficient free disk space.