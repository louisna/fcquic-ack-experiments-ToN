import pandas as pd
import seaborn as sns
from utils import *
import os
import matplotlib.pyplot as plt


def get_directories(root):
    res = list()
    for subdir in os.listdir(root):
        if not subdir.startswith("res-False"): continue
        tab = subdir.split("-")
        res.append((int(tab[-2]), os.path.join(root, subdir)))
    return res


def read_value(s):
    if s[-1] == ",": s = s[:-1]
    idx = -2
    if s[-2:] == "ms": factor = 1000
    elif s[-2:] == "µs": factor = 1000 * 1000
    elif s[-2:] == "ns": factor = 1000 * 1000 * 1000
    elif s[-1] == "s": 
        factor = 1
        idx = -1
    else:
        print(s)
    return float(s[:idx]) / factor


def get_busy(subdir, nb_recv):
    filepath = os.path.join(subdir, "tokio_total.log")
    with open(filepath) as fd:
        data = fd.read().split("\n")
    res = list()
    for line in data:
        tab = line.split(" ")
        if len(tab) < 20: continue
        total_busy = read_value(tab[12])
        elapsed = read_value(tab[20])
        res.append((nb_recv, total_busy / elapsed))
    
    return res


def get_idle(subdir, nb_recv):
    filepath = os.path.join(subdir, "tokio_controller.log")
    with open(filepath) as fd:
        data = fd.read().split("\n")
    res = list()
    for line in data:
        tab = line.split(" ")
        if len(tab) < 20: continue
        total_idle = read_value(tab[14])
        count = int(tab[12][:-1])
        if count == 0: continue
        res.append((nb_recv, total_idle / count))
    
    return res
        


def plot_business_idle(dir_labels):
    fig, axs = plt.subplots(2, 1, sharex=True)
    
    res = list()
    res2 = list()
    for nb_recv, subdir in dir_labels:
        res += get_busy(subdir, nb_recv)
        res2 += get_idle(subdir, nb_recv)
    df = pd.DataFrame(res, columns=["Nb Recv", "Business"])
    df2 = pd.DataFrame(res2, columns=["Nb Recv", "Idle"])

    # Filter out zeroes.
    df = df[df["Business"] > 0]
    df2 = df2[df2["Idle"] > 0]

    sns.violinplot(data=df, ax=axs[0], x="Nb Recv", y="Business")
    sns.boxplot(data=df2, ax=axs[1], x="Nb Recv", y="Idle", showfliers=False)

    plt.savefig(f"business.pdf", bbox_inches="tight")


if __name__ == "__main__":
    dir_labels = get_directories(".")
    plot_business_idle(dir_labels)