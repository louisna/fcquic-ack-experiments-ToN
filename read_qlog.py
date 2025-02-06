import argparse
from jsonseq.decode import JSONSeqDecoder
import matplotlib.pyplot as plt
import numpy as np


def read_json(filename):
    with open(filename) as fd:
        data = [obj for obj in JSONSeqDecoder().decode(fd)]
    return data


def read_cwin(args):
    data = read_json(args.filename)
    cwin = list()
    for obj in data[1:]:
        if obj["name"] == "recovery:metrics_updated":
            if "congestion_window" in obj["data"]:
                print(f"TIME-{obj['time']}-RESULT-CWIN {obj['data']['congestion_window']}")
                cwin.append((obj["time"], obj["data"]["congestion_window"]))

    x = [i[0] for i in cwin]
    y = [i[1] for i in cwin]

    if args.plot:
        fig, ax = plt.subplots()
        ax.plot(x, y)
        plt.savefig("cwnd.png")

    return x, y


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("filename", help="Filename containing the sQLOG trace; or list separated by commas")
    parser.add_argument("--plot", help="Plot also a figure", action="store_true")
    args = parser.parse_args()

    read_cwin(args)
