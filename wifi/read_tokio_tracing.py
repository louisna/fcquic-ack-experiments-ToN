import pandas as pd
import seaborn as sns
from utils import *
import os
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker


def get_directories(root):
    res = list()
    for subdir in os.listdir(root):
        if not subdir.startswith("ctl-"): continue
        tab = subdir.split("-")
        res.append((int(tab[-3]), int(tab[-2]), int(tab[-1]), os.path.join(root, subdir)))
    print(res)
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


def get_busy(subdir, nb_ctl, timer, nb_recv):
    filepath = os.path.join(subdir, "tokio_total.log")
    with open(filepath) as fd:
        data = fd.read().split("\n")
    res = list()
    for line in data:
        tab = line.split(" ")
        if len(tab) < 20: continue
        # Filter to avoid too small values.
        total_park_count = int(tab[6][:-1])
        if total_park_count < 50: continue
        total_busy = read_value(tab[12])  # Was 12 for total busy duration.
        elapsed = read_value(tab[20])
        res.append((nb_ctl, timer, nb_recv, total_busy / elapsed))
    
    return res


def get_busy_task(subdir, nb_ctl, timer, nb_recv, filename="tokio_controller.log"):
    filepath = os.path.join(subdir, filename)
    with open(filepath) as fd:
        data = fd.read().split("\n")
    res = list()
    for line in data[10:-10]:
        tab = line.split(" ")
        if len(tab) < 20: continue
        total_idle = read_value(tab[14])
        total_sche = read_value(tab[20])
        total_poll = read_value(tab[24])
        if total_sche + total_sche + total_poll == 0: continue
        res.append((nb_ctl, timer, nb_recv, total_poll / (total_poll + total_idle + total_sche)))
    
    return res
        

def plot_business_idle(dir_labels):
    fig, axs = plt.subplots(2, 1, sharex=True)
    
    res = list()
    res2 = list()
    for nb_recv, subdir in dir_labels:
        res += get_busy(subdir, nb_recv)
        res2 += get_busy_task(subdir, nb_recv)
    df = pd.DataFrame(res, columns=["Nb Recv", "Business"])
    df2 = pd.DataFrame(res2, columns=["Nb Recv", "Idle"])

    # Filter out zeroes.
    df = df[df["Business"] > 0]
    df2 = df2[df2["Idle"] > 0]

    sns.violinplot(data=df, ax=axs[0], x="Nb Recv", y="Business")
    sns.boxplot(data=df2, ax=axs[1], x="Nb Recv", y="Idle", showfliers=False)

    plt.savefig(f"business.pdf", bbox_inches="tight")


def plot_busy_idle_compare(dir_labels):
    fig, axs = plt.subplots(3, 1, sharex=True)

    for ax in axs:
        put_shade(ax, xs=[0.5 + i for i in range(5)])

    res_busy = list()
    res_idle = list()
    res_idle_leaf = list()
    for nb_ctl, timer, nb_recv, subdir in dir_labels:
        res_busy += get_busy(subdir, nb_ctl, timer, nb_recv)
        res_idle += get_busy_task(subdir, nb_ctl, timer, nb_recv)
        for i in range(nb_ctl):
            res_idle_leaf += get_busy_task(subdir, nb_ctl, timer, nb_recv, filename=f"tokio_controller_leaf_{i}.log")
    df_busy = pd.DataFrame(res_busy, columns=["Nbcontrollers", "Timer", "NbRecv", "Business"])
    df_idle = pd.DataFrame(res_idle, columns=["Nbcontrollers", "Timer", "NbRecv", "Idle"])
    df_idle_leaf = pd.DataFrame(res_idle_leaf, columns=["Nbcontrollers", "Timer", "NbRecv", "Idle"])

    df_busy["Business"] = df_busy["Business"] / 24 * 100
    df_idle["Idle"] *= 100
    df_idle_leaf["Idle"] *= 100

    colors = sns.color_palette("colorblind")
    sns.violinplot(data=df_busy, ax=axs[0], x="Nbcontrollers", y="Business", hue="Timer", legend=False, palette=colors[2:], fill=False, density_norm="width", cut=0)
    sns.violinplot(data=df_idle, ax=axs[1], x="Nbcontrollers", y="Idle", hue="Timer", palette=colors[2:], legend=False, fill=False, density_norm="width", cut=0)
    a = sns.violinplot(data=df_idle_leaf, ax=axs[2], x="Nbcontrollers", y="Idle", hue="Timer", palette=colors[2:], legend="auto", fill=False, density_norm="width", cut=0)

    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    labels = ["FCQUIC", r"FCQUIC$_{10}$"]
    legend = fig.legend(handles=h, ncols=2, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.8, 1.03))
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    for ax in axs:
        # ax.set_yscale("log")
        ax.grid(True)
    
    axs[2].set_ylabel("")
    axs[0].set_ylabel("")
    axs[1].set_ylabel("Workload [\%]")
    axs[2].set_xlabel("Number of leaf controllers")

    axs[1].set_title("Root controller", fontsize=12)
    axs[2].set_title("Leaf controllers", fontsize=12)
    axs[0].set_ylim((-3, 103))

    plt.subplots_adjust(hspace=0.3)

    # axs[1].set_ylabel("")
    # axs[1].set_ylim((-0.01, 0.2))
    # axs[0].set_ylim((-1, 20))
    # axs[0].set_xlabel("Busy [%]")
    # axs[1].set_xlabel("Idle [s]")

    plt.savefig("busy_idle.pdf", bbox_inches="tight")


def plot_busy_idle_compare_by_recv(dir_labels):
    fig, axs = plt.subplots(3, 1, sharex=True)

    for ax in axs:
        put_shade(ax, xs=[0.5 + i for i in range(10)])

    res_busy = list()
    res_idle = list()
    res_idle_leaf = list()
    for nb_ctl, timer, nb_recv, subdir in dir_labels:
        res_busy += get_busy(subdir, nb_ctl, timer, nb_recv)
        res_idle += get_busy_task(subdir, nb_ctl, timer, nb_recv)
        for i in range(nb_ctl):
            res_idle_leaf += get_busy_task(subdir, nb_ctl, timer, nb_recv, filename=f"tokio_controller_leaf_{i}.log")
    df_busy = pd.DataFrame(res_busy, columns=["Nbcontrollers", "Timer", "NbRecv", "Business"])
    df_idle = pd.DataFrame(res_idle, columns=["Nbcontrollers", "Timer", "NbRecv", "Idle"])
    df_idle_leaf = pd.DataFrame(res_idle_leaf, columns=["Nbcontrollers", "Timer", "NbRecv", "Idle"])

    df_busy["Business"] = df_busy["Business"] / 10 * 100
    df_idle["Idle"] *= 100
    df_idle_leaf["Idle"] *= 100

    for df in [df_busy, df_idle, df_idle_leaf]:
        df["NbRecv"] *= 4

    colors = sns.color_palette("colorblind")
    sns.violinplot(data=df_busy, ax=axs[0], x="NbRecv", y="Business", hue="Timer", legend=False, palette=colors[2:], fill=False, density_norm="width", cut=0)
    sns.violinplot(data=df_idle, ax=axs[1], x="NbRecv", y="Idle", hue="Timer", legend=False, palette=colors[2:], fill=False, density_norm="width", cut=0)
    a = sns.violinplot(data=df_idle_leaf, ax=axs[2], x="NbRecv", y="Idle", hue="Timer", palette=colors[2:], fill=False, density_norm="width", cut=0, legend="auto")
    labels = ["FCQUIC"] + [r"FCQUIC$_{10}$"]
    h, l = a.get_legend_handles_labels()
    a.legend_.remove()
    legend = fig.legend(handles=h, ncols=2, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.8, 1.03))
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    for ax in axs:
        ax.grid(True)
    
    axs[2].set_ylabel("")
    axs[0].set_ylabel("")
    axs[1].set_ylabel("Workload [\%]")
    axs[2].set_xlabel("Number of receivers")

    axs[1].set_title("Root controller", fontsize=12)
    axs[2].set_title("Leaf controllers", fontsize=12)

    # axs[1].set_ylim((-0.01, 0.2))
    axs[0].set_ylim((-3, 103))
    # axs[0].set_yticks([0.1, 1, 10])
    # axs[0].yaxis.set_major_formatter(mticker.ScalarFormatter())
    # axs[0].set_xlabel("Busy [%]")
    # axs[1].set_xlabel("Idle [s]")

    plt.subplots_adjust(hspace=0.3)

    plt.savefig("busy_idle_nb_recv.pdf", bbox_inches="tight")


def plot_busy_idle_itd(dir_labels):
    fig, axs = plt.subplots(4, 1, sharex=True)

    for ax in axs:
        put_shade(ax, xs=[0.5 + i for i in range(10)])

    res_busy = list()
    res_idle = list()
    res_idle_leaf = list()
    res_idle_itd = list()
    for nb_ctl, timer, nb_recv, subdir in dir_labels:
        res_busy += get_busy(subdir, nb_ctl, timer, nb_recv)
        res_idle += get_busy_task(subdir, nb_ctl, timer, nb_recv)
        for i in range(nb_ctl):
            res_idle_leaf += get_busy_task(subdir, nb_ctl, timer, nb_recv, filename=f"tokio_controller_leaf_{i}.log")
            if i == nb_ctl - 1: continue
            res_idle_itd += get_busy_task(subdir, nb_ctl, timer, nb_recv, filename=f"tokio_controller_itd_{i}.log")
    df_busy = pd.DataFrame(res_busy, columns=["Nbcontrollers", "Timer", "NbRecv", "Business"])
    df_idle = pd.DataFrame(res_idle, columns=["Nbcontrollers", "Timer", "NbRecv", "Idle"])
    df_idle_leaf = pd.DataFrame(res_idle_leaf, columns=["Nbcontrollers", "Timer", "NbRecv", "Idle"])
    df_idle_itd = pd.DataFrame(res_idle_itd, columns=["Nbcontrollers", "Timer", "NbRecv", "Idle"])

    df_busy["Business"] = df_busy["Business"] / 24 * 100
    df_idle["Idle"] *= 100
    df_idle_leaf["Idle"] *= 100
    df_idle_itd["Idle"] *= 100

    colors = sns.color_palette("colorblind")
    sns.violinplot(data=df_busy, ax=axs[0], x="Nbcontrollers", y="Business", legend=False, palette=colors, fill=False, density_norm="width", cut=0)
    sns.violinplot(data=df_idle, ax=axs[1], x="Nbcontrollers", y="Idle", palette=colors, legend=False, fill=False, density_norm="width", cut=0)
    sns.violinplot(data=df_idle_leaf, ax=axs[2], x="Nbcontrollers", y="Idle", palette=colors, legend=False, fill=False, density_norm="width", cut=0)
    sns.violinplot(data=df_idle_itd, ax=axs[3], x="Nbcontrollers", y="Idle", palette=colors, legend=False, fill=False, density_norm="width", cut=0)

    labels = labels = ["FCQUIC"] + ["_"] * (7 * 4 + 7) + [r"FCQUIC$_{10}$"]
    handles, _ = axs[0].get_legend_handles_labels()
    legend = fig.legend(handles, ncols=2, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.8, 1.03))
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    for ax in axs:
        # ax.set_yscale("log")
        ax.grid(True)
    
    axs[2].set_ylabel("")
    axs[0].set_ylabel("")
    axs[1].set_ylabel("Workload [\%]")
    axs[2].set_xlabel("Number of leaf controllers")

    axs[1].set_title("Root controller", fontsize=12)
    axs[2].set_title("Leaf controllers", fontsize=12)
    axs[0].set_ylim((-3, 103))

    plt.subplots_adjust(hspace=0.3)

    # axs[1].set_ylabel("")
    # axs[1].set_ylim((-0.01, 0.2))
    # axs[0].set_ylim((-1, 20))
    # axs[0].set_xlabel("Busy [%]")
    # axs[1].set_xlabel("Idle [s]")

    plt.savefig("workload-itd.pdf", bbox_inches="tight")


if __name__ == "__main__":
    latexify(fig_height=FIG_HEIGHT, nb_subplots_line=2, columns=1)
    
    # By nb ctl.
    dir_labels = get_directories("../scaling/tokio_tracing")
    plot_busy_idle_compare(dir_labels)

    dir_labels = get_directories("../scaling/tokio_tracing/by_recv")
    plot_busy_idle_compare_by_recv(dir_labels)

    # dir_labels = get_directories("../scaling/tokio_tracing/by_nb_itd")
    # plot_busy_idle_itd(dir_labels)