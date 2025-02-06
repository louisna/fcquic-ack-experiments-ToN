import argparse
import matplotlib.pyplot as plt
import os

FILES = ["mc.txt", "uc-down.txt", "uc-up.txt"]
LABELS = ["MC", "UC-DOWN", "UC-UP"]


def parse_tshark_file(filename, label=None, print_result=False):
    with open(filename) as fd:
        data = [i for i in fd.readlines()]

    # Skip the first 12 lines that contain headers, adn the last two lines for trail.
    data = data[12:-2]

    x = list()
    y = list()

    for line in data:
        tab = [i.strip() for i in line.split()]
        bytes = int(tab[-2])
        bw = bytes * 8 / 1000000
        x.append(float(tab[1]))
        y.append(bw)

        if print_result and label is not None:
            print(f"TIME-{tab[1]}-RESULT-{label} {bw}")

    return x, y


def parse_tshark_dir(args):
    for filename, label in zip(FILES, LABELS):
        filepath = os.path.join(args.directory, filename)
        parse_tshark_file(filepath, label=label, print_result=True)


def plot_throughput(args):
    fig, ax = plt.subplots()

    labels = ["Unlimited", "Limited (10 Mbps)", "OACK (10 Mbps)"]

    for i, (f, label) in enumerate(zip(FILES, labels)):
        print(f)
        x, y = parse_tshark_file(f)
        if i == 1:
            y = [i / 5 for i in y]

        ax.plot(x, y, label=label)
    ax.legend()
    ax.set_xlabel("Time [s]")
    ax.set_ylabel("Throughput at the source [Mbps]")
    ax.set_yticks([0, 10, 100, 300])
    ax.set_ylim((0, 100))
    ax.grid(True)
    # ax.set_yscale("log")
    plt.savefig(f"throughput.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", help="Directory containing the files to read")

    args = parser.parse_args()

    # plot_throughput(args)

    parse_tshark_dir(args)