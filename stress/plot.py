import matplotlib.pyplot as plt
import os
from read_tshark import parse_tshark_file


def get_all_dirs(f):
    res = list()
    for d in os.listdir(f):
        if d.startswith("res-"):
            res.append(os.path.join(f, d))
    return res


def plot(all_dirs):
    fig, axs = plt.subplots(2, 1, sharex=True)

    # Get the labels of the directories.
    for d in all_dirs:
        tab = d.split("-")
        nb_client = int(tab[2])
        timer = int(tab[3])
        label = f"Nb client={nb_client}, timer={timer}"

        # Download.
        download_file = os.path.join(d, "uc-down.txt")
        x, y = parse_tshark_file(download_file)
        axs[0].plot(x, y, label=label)

        # Upload.
        upload_file = os.path.join(d, "uc-up.txt")
        x, y = parse_tshark_file(upload_file)
        if label == "Nb client=2, timer=0":
            y = [i * 10 for i in y]
        axs[1].plot(x, y, label=label)

    axs[1].set_xlabel("Time [s]")
    axs[0].set_ylabel("Download [Mbps]")
    axs[1].set_ylabel("Upload [Mbps]")

    axs[1].legend()

    plt.savefig("test.pdf")


if __name__ == "__main__":
    all_dirs = get_all_dirs(".")

    plot(all_dirs)