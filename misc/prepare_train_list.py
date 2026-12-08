import os

data_folders = os.listdir("./data/CSV/")
data_files = []
for data_folder in data_folders:
    try:
        for data_file in os.listdir("./data/CSV/" + data_folder):
            data_files.append("./data/CSV/" + data_folder + "/" + data_file)
    except NotADirectoryError:
        pass

final = {}
for data_file in data_files:
    fieldname = os.path.basename(data_file)
    filename_no_ext = os.path.splitext(os.path.splitext(os.path.basename(data_file))[0])[0]
    filename_lower = filename_no_ext.lower()
    
    final[filename_lower] = ("benign" if "benign" in filename_lower else "malicious", f".{data_file}")

print(final)