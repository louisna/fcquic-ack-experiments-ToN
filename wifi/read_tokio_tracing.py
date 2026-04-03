import pandas as pd
import seaborn as sns
from utils import *
import os
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler


def get_directories(root, max_rate=False):
    res = list()
    for subdir in os.listdir(root):
        if not subdir.startswith("ctl-"): continue
        tab = subdir.split("-")
        if max_rate:
            t = (int(tab[-4]), tab[-3], int(tab[-2]), int(tab[-1]), os.path.join(root, subdir))
        else:
            t = (int(tab[-3]), tab[-2], int(tab[-1]), os.path.join(root, subdir))
        res.append(t)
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


def get_busy(subdir, nb_ctl, timer, nb_recv, max_rate=None):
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
        total_busy = read_value(tab[14])  # Was 12 for total busy duration.
        elapsed = read_value(tab[22])
        if max_rate is None:
            res.append((float(tab[0]), nb_ctl, timer, nb_recv, total_busy / elapsed))
        else:
            res.append((float(tab[0]), nb_ctl, timer, nb_recv, max_rate, total_busy / elapsed))
    
    return res


def get_busy_task(subdir, nb_ctl, timer, nb_recv, filename="tokio_controller.log", max_rate=None):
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
        if max_rate is None:
            res.append((int(tab[0]), nb_ctl, timer, nb_recv, total_poll / (total_poll + total_idle + total_sche)))
        else:
            res.append((int(tab[0]), nb_ctl, timer, nb_recv, max_rate, total_poll / (total_poll + total_idle + total_sche)))
    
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
    legend = fig.legend(handles=h, ncols=2, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.8, 1.05))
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

    plt.savefig("fr_busy_idle.pdf", bbox_inches="tight")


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
    legend = fig.legend(handles=h, ncols=2, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.8, 1.05))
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

    plt.savefig("fr_busy_idle_nb_recv.pdf", bbox_inches="tight")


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


def ack_rate_cpu_load():
    latexify(fig_height=FIG_HEIGHT, nb_subplots_line=2, columns=1)

    # First get the CPU load of the leaf controller.
    # We will do x4 (approximation because we have 4 controllers :/)
    dir_labels = get_directories("../scaling/tokio_tracing/by_recv")

    res_leaf = list()
    for nb_ctl, timer, nb_recv, subdir in dir_labels:
        res_leaf += get_busy(subdir, nb_ctl, timer, nb_recv)
        # res_leaf += get_busy_task(subdir, nb_ctl, timer, nb_recv)  # filename=f"tokio_controller_leaf_{i}.log"
        # for i in range(nb_ctl):
        #     res_leaf += get_busy_task(subdir, nb_ctl, timer, nb_recv, filename=f"tokio_controller_leaf_{i}.log")
    
    df_tokio = pd.DataFrame(res_leaf, columns=["time", "nb_ctl", "timer", "NB_CLIENTS", "busy"])
    df_tokio = df_tokio[df_tokio["busy"] > 0]
    # df_tokio["busy"] *= 4

    # Now get the ack rate with the time.
    df_time_0 = pd.read_csv("../scaling/res-28-11-tokio-time.csv")
    df_time_0["timer"] = 0
    df_time_10 = pd.read_csv("../scaling/res-28-11-tokio-10-time.csv")
    df_time_10["timer"] = 10
    df_time = pd.concat([df_time_0, df_time_10])
    df_time = df_time[df_time["CLIENT-RATE"] > 10000]

    # Get the ratio of the medians.
    nb_recvs = sorted(df_time["NB_CLIENTS"].unique())

    data = list()
    for nb_recv in nb_recvs:
        if nb_recv == 15: continue
        # Compute ratio of ack rate.
        ack_rate_0 = df_time.loc[(df_time["NB_CLIENTS"] == nb_recv) & (df_time["timer"] == 0)]["CLIENT-RATE"].median()
        ack_rate_10 = df_time.loc[(df_time["NB_CLIENTS"] == nb_recv) & (df_time["timer"] == 10)]["CLIENT-RATE"].median()

        # Compute the ratio of business.
        busy_0 = df_tokio.loc[(df_tokio["NB_CLIENTS"] == nb_recv) & (df_tokio["timer"] == 0)]["busy"].median()
        busy_10 = df_tokio.loc[(df_tokio["NB_CLIENTS"] == nb_recv) & (df_tokio["timer"] == 10)]["busy"].median()
        print((nb_recv, ack_rate_10 / ack_rate_0, busy_10 / busy_0))
        data.append((nb_recv, ack_rate_10 / ack_rate_0, busy_10 / busy_0))
    df = pd.DataFrame(data, columns=["nb_recv", "ack_rate", "busy"])

    fig, ax = plt.subplots()
    sns.lineplot(data=df, x="nb_recv", y="ack_rate", ax=ax)
    sns.lineplot(data=df, x="nb_recv", y="busy", ax=ax)
    plt.savefig("test.pdf", bbox_inches="tight")

    # for the_timer in [0, 10]:
    #     for nb_client in [1, 5, 10, 20]:
    #         fig, axs = plt.subplots(2, 1, sharex=True)
    #         df_0 = df_time.loc[(df_time["timer"] == the_timer) & (df_time["NB_CLIENTS"] == nb_client)]
    #         tokio_0 = df_tokio.loc[(df_tokio["timer"] == the_timer) & (df_tokio["NB_CLIENTS"] == nb_client)]

    #         df_0["time"] = df_0["time"] - df_0["time"].iloc[0]
    #         tokio_0["time"] = (tokio_0["time"] - tokio_0["time"].iloc[0]) / 1000

    #         sns.lineplot(data=df_0, x="time", y="CLIENT-RATE", ax=axs[0])
    #         sns.lineplot(data=tokio_0, x="time", y="busy", ax=axs[1])

    #         plt.savefig(f"test-{the_timer}-{nb_client}.pdf")

    # timers = [0]
    # nb_clients = [5, 10, 20]
    # new_frame = list()
    # for timer in timers:
    #     for nb_client in nb_clients:
    #         tokio = df_tokio.loc[(df_tokio["NB_CLIENTS"] == nb_client) & (df_tokio["timer"] == timer)]
    #         time = df_time.loc[(df_time["NB_CLIENTS"] == nb_client) & (df_time["timer"] == timer) & (df_time["SOURCE-RATE"] > 0)]
    #         time_sorted = time.sort_values("SOURCE-RATE", ascending=False).reset_index(drop=True)
    #         tokio_sorted = tokio.sort_values("busy", ascending=False).reset_index(drop=True)
    #         # tokio_sorted = tokio
    #         # time_sorted = time

    #         values = tokio_sorted["busy"].values
    #         padded = np.concatenate([
    #             values[:len(time_sorted)],
    #             [np.nan] * max(0, len(time_sorted) - len(values))
    #         ])

    #         time_sorted["busy"] = padded
    #         new_frame.append(time_sorted)

    # fig, ax = plt.subplots()
    # df = pd.concat(new_frame)
    # df = df.loc[(df["SOURCE-RATE"].notnull()) & (df["busy"].notnull())]

    # print(df[df["busy"] > 0.95])
    # sns.scatterplot(data=df, x="CLIENT-RATE", y="busy", ax=ax)
    # ax.set_xscale("log")
    # plt.savefig("fr_cpu_ack_rate.pdf", bbox_inches="tight")


def test():
    dir_labels = get_directories("../scaling/tokio-03-10-ack-2", max_rate=True)

    res_leaf = list()
    for nb_ctl, timer, nb_recv, max_rate, subdir in dir_labels:
        res_leaf += get_busy(subdir, nb_ctl, timer, nb_recv, max_rate=max_rate)
        # res_leaf += get_busy_task(subdir, nb_ctl, timer, nb_recv, max_rate=max_rate, filename=f"tokio_recv.log")
        # for i in range(nb_ctl):
        #     res_leaf += get_busy_task(subdir, nb_ctl, timer, nb_recv, filename=f"tokio_controller_leaf_{i}.log", max_rate=max_rate)
    
    df = pd.DataFrame(res_leaf, columns=["time", "nb_ctl", "timer", "NB_CLIENTS", "MAX_ACK_RATE", "busy"])
    df = df[df["busy"] > 0.1]

    df_time = pd.read_csv("../scaling/res-03-10-fcquic-ack-2.csv")
    df_time_im = pd.read_csv("../scaling/res-03-10-fcquic-cpu-by-ack-rate-immediate.csv")

    nb_recv = sorted(df_time["NB_CLIENTS"].unique())
    max_ack_rate = sorted(df_time["MAX_ACK_RATE"].unique())
    
    data = list()
    metric = "y_ACKDELAY-SUM"
    
    for recv in nb_recv:
        for ack_rate in max_ack_rate:
            busy = df.loc[(df["NB_CLIENTS"] == recv) & (df["MAX_ACK_RATE"] == ack_rate) & (df["timer"] == "adaptive")]["busy"].mean()

            real_ack_rate = df_time.loc[(df_time["NB_CLIENTS"] == recv) & (df_time["MAX_ACK_RATE"] == ack_rate)][metric].median()

            rct = df_time.loc[(df_time["NB_CLIENTS"] == recv) & (df_time["MAX_ACK_RATE"] == ack_rate)]["y_RCT"].median()
            if rct < 50000:
                data.append((busy, real_ack_rate, recv, ack_rate))

            if busy > 6 and real_ack_rate < 1e8:
                print("WTF", busy, real_ack_rate / 1000000, recv, ack_rate / 1000000)
    
        # Same but for immediate ack.
        busy = df.loc[(df["NB_CLIENTS"] == recv) & (df["timer"] == "0")]["busy"].median()
        # real_ack_rate = df_time_im.loc[(df_time_im["NB_CLIENTS"] == recv)][metric].median()
        # data.append((busy, real_ack_rate, recv, ack_rate))

    
    # df2 = pd.DataFrame(data, columns=["busy", "ack-rate", "nb-recv", "cap-rate"])

    # df = pd.read_csv("../scaling/res-03-11-fcquic-ack-again-TLOAD.csv")
    # #df2 = df2[df2["y_server-CPUSUM"] > 300]
    # df31 = pd.read_csv("../scaling/res-03-11-fcquic-ack-again-time.csv")
    # df2 = pd.read_csv("../scaling/res-03-12-fcquic-ack-delay-update-3-TLOAD.csv")
    # df2 = pd.concat([df, df2])
    # df3 = pd.read_csv("../scaling/res-03-12-fcquic-ack-delay-update-3-time.csv")
    # df3 = pd.concat([df31, df3])


    ack_rates = [50, 100, 250, 500]
    data_load = list()
    data_time = list()
    data_rct = list()
    for ack_rate in ack_rates:
        df2 = pd.read_csv(f"../scaling/res-03-12-fcquic-scale-{ack_rate}Mbps-TLOAD.csv")
        df2["NB_CLIENTS"] *= 4
        df3 = pd.read_csv(f"../scaling/res-03-12-fcquic-scale-{ack_rate}Mbps-time.csv")
        df3["NB_CLIENTS"] *= 4
        df4 = pd.read_csv(f"../scaling/res-03-12-fcquic-scale-{ack_rate}Mbps.csv")
        df4["NB_CLIENTS"] *= 4
        df2["MAX_ACK_RATE"] = ack_rate * 1000000
        df3["MAX_ACK_RATE"] = ack_rate * 1000000
        df4["MAX_ACK_RATE"] = ack_rate * 1000000

        data_load.append(df2)
        data_time.append(df3)
        data_rct.append(df4)
    
    # For fewer receivers.
    df = pd.read_csv("../scaling/res-03-11-fcquic-ack-again-TLOAD.csv")
    df["NB_CLIENTS"] *= 4
    df = df.loc[(df["MAX_ACK_RATE"] == 100000000) | (df["MAX_ACK_RATE"] == 250000000)]
    # data_load.append(df)
    df = pd.read_csv("../scaling/res-03-11-fcquic-ack-again-time.csv")
    df["NB_CLIENTS"] *= 4
    df = df.loc[(df["MAX_ACK_RATE"] == 100000000) | (df["MAX_ACK_RATE"] == 250000000)]
    # data_time.append(df)
    df = pd.read_csv("../scaling/res-03-11-fcquic-ack-again.csv")
    df["NB_CLIENTS"] *= 4
    df = df.loc[(df["MAX_ACK_RATE"] == 100000000) | (df["MAX_ACK_RATE"] == 250000000)]
    # data_rct.append(df)
    
    data_load = pd.concat(data_load)
    data_time = pd.concat(data_time)
    data_rct = pd.concat(data_rct)

    data = list()
    nb_recv = sorted(data_load["NB_CLIENTS"].unique())
    max_ack_rates = sorted(data_load["MAX_ACK_RATE"].unique())
    for recv in nb_recv:
        for ack_rate in max_ack_rates:

            load = data_load.loc[(data_load["NB_CLIENTS"] == recv) & (data_load["MAX_ACK_RATE"] == ack_rate)]["y_server-CPUSUM"].quantile(0.9)
            load_50 = data_load.loc[(data_load["NB_CLIENTS"] == recv) & (data_load["MAX_ACK_RATE"] == ack_rate)]["y_server-CPUSUM"].quantile(0.5)

            rate = data_time.loc[(data_time["NB_CLIENTS"] == recv) & (data_time["MAX_ACK_RATE"] == ack_rate)]["y_CLIENT-RATE"].median()
            source = data_time.loc[(data_time["NB_CLIENTS"] == recv) & (data_time["MAX_ACK_RATE"] == ack_rate)]["y_SOURCE-RATE"].median()
            mc = data_time.loc[(data_time["NB_CLIENTS"] == recv) & (data_time["MAX_ACK_RATE"] == ack_rate)]["y_MC-RATE"].median()
            print(recv, ack_rate, mc)
            uc = data_time.loc[(data_time["NB_CLIENTS"] == recv) & (data_time["MAX_ACK_RATE"] == ack_rate)]["y_UC-RATE"].median()

            data.append((load, rate, recv, ack_rate, source, mc, uc, load_50))

    df = pd.DataFrame(data, columns=["LOAD", "RATE", "NB_CLIENTS", "MAX_ACK_RATE", "SOURCE_RATE", "MC-RATE", "UC-RATE", "LOAD-50"])

    latexify(fig_height=FIG_HEIGHT * 2)
    fig, axs = plt.subplots(2, 2)

    print(df.corr())

    df["MAX_ACK_RATE"] /= 2000000

    # sns.boxplot(data=data_load, x="NB_CLIENTS", y="y_server-CPUSUM", hue="MAX_ACK_RATE", ax=ax, palette=sns.color_palette("colorblind"))
    for i, load in enumerate(["LOAD-50", "LOAD"]):
        ax = axs[0, i]
        legend = i == 1
        bbb = sns.scatterplot(data=df, x="NB_CLIENTS", y=load, hue="MAX_ACK_RATE", ax=ax, palette=sns.color_palette("colorblind"), style="MAX_ACK_RATE", s=50, legend=legend)

        gb = df.groupby(["MAX_ACK_RATE"])
        colors = sns.color_palette("colorblind")
        data_infer = list()
        for j, (name, sub) in enumerate(gb):
            m, b = np.polyfit(sub["NB_CLIENTS"], sub[load], 1)
        
            x = list(range(1, max(nb_recv)))
            y = [m * i + b for i in x]
            for k in range(len(x)):
                data_infer.append([x[k], y[k], name])
            
            # ax.plot(x, y, color=colors[j], linestyle=styles[j])
        
        data_infer = pd.DataFrame(data_infer, columns=["X", "Y", "MAX_ACK_RATE"])
        
        sns.lineplot(data=data_infer, x="X", y="Y", hue="MAX_ACK_RATE", ax=ax, palette=colors, style="MAX_ACK_RATE", legend=False, linewidth=LINEWIDTH)

        ax.set_ylim((0, 900))
    
    h, l = bbb.get_legend_handles_labels()
    bbb.legend_.remove()

    legend = fig.legend(handles=h, ncols=5, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=l, bbox_to_anchor=(0.91, 0.975), handlelength=1.5, title=r"Max ack rate ($C$) [Mbps]")  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)
    legend_title_left(legend)
    
    # Show the true acknowledgment rate.
    data_rct2 = data_rct.loc[data_rct["y_CLIENT-RATE-SUM"].notnull()]    
    data_rct2["y_CLIENT-RATE-SUM"] /= 1000000
    sns.lineplot(data=data_rct2, x="NB_CLIENTS", y="y_CLIENT-RATE-SUM", hue="MAX_ACK_RATE", palette=sns.color_palette("colorblind"), ax=axs[1, 0], legend=False, style="MAX_ACK_RATE", linewidth=LINEWIDTH)

    # Show the effective bandwidth.
    data_rct = data_rct.loc[data_rct["y_RCT"].notnull()] 
    data_rct["EBW"] = 1000 * 8 / data_rct["y_RCT"] * 1000
    data_rct["MAX_ACK_RATE"] = data_rct["MAX_ACK_RATE"] / 2000000
    a = sns.lineplot(data=data_rct, x="NB_CLIENTS", y="EBW", hue="MAX_ACK_RATE", palette=sns.color_palette("colorblind"), ax=axs[1, 1], style="MAX_ACK_RATE", linewidth=LINEWIDTH)

    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    legend = fig.legend(handles=h, ncols=5, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=l, bbox_to_anchor=(0.91, 0.5), handlelength=1.5, title=r"Max ack rate ($C$) [Mbps]")  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    legend_title_left(legend)

    for line in axs:
        for ax in line:
            ax.set_xlabel("Number of clients")
            ax.grid(True)
            ax.set_axisbelow(True)
            ax.set_xticks([0, 250, 500, 750, 1000])
    
    axs[0, 0].set_ylabel("Median CPU load [\%]")
    axs[0, 0].yaxis.set_label_coords(-0.2,0.4)
    axs[0, 1].set_ylabel(r"$q_{90}$ CPU load [\%]")
    axs[1, 0].set_ylabel("ACK rate [Mbps]")
    axs[1, 1].set_ylabel("Goodput [Mbps]")
    axs[1, 0].set_yticks([0, 50, 100, 150, 200])
    axs[1, 1].set_yticks([0, 100, 200, 300])
    plt.subplots_adjust(wspace=0.4, hspace=0.6)
    plt.savefig("fr_cpu_scaling.pdf", bbox_inches="tight")

    # fig, ax = plt.subplots()
    # data_rct2 = data_rct.loc[data_rct["y_CLIENT-RATE-SUM"].notnull()]    
    # sns.boxplot(data=data_rct2, x="NB_CLIENTS", y="y_CLIENT-RATE-SUM", hue="MAX_ACK_RATE", palette=sns.color_palette("colorblind"), ax=ax)
    # plt.savefig("test2.pdf", bbox_inches="tight")

    # fig, ax = plt.subplots()
    # data_rct = data_rct.loc[data_rct["y_RCT"].notnull()]    
    # sns.boxplot(data=data_rct, x="NB_CLIENTS", y="y_RCT", hue="MAX_ACK_RATE", palette=sns.color_palette("colorblind"), ax=ax)
    # plt.savefig("test3.pdf", bbox_inches="tight")

    # fig, ax = plt.subplots()
    # data_rct = data_rct.loc[data_rct["y_MC-RATE-SUM"].notnull()]    
    # sns.boxplot(data=data_rct, x="NB_CLIENTS", y="y_MC-RATE-SUM", hue="MAX_ACK_RATE", palette=sns.color_palette("colorblind"), ax=ax)
    # plt.savefig("test4.pdf", bbox_inches="tight")

    X = df[['RATE', 'NB_CLIENTS']]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df[['RATE', 'NB_CLIENTS']])
    y = df['LOAD']
    model = LinearRegression().fit(X_scaled, y)
    print(f" (RATE)       = {model.coef_[0]:.4f}")
    print(f" (NB_CLIENTS) = {model.coef_[1]:.4f}")
    print(f"R             = {model.score(X_scaled, y):.4f}")

    alpha_C = model.coef_[0] / scaler.scale_[0]  # coefficient pour C en unités originales
    gamma_n = model.coef_[1] / scaler.scale_[1]  # coefficient pour n en unités originales

    intercept = model.intercept_ - model.coef_[0] * scaler.mean_[0] / scaler.scale_[0] \
                                - model.coef_[1] * scaler.mean_[1] / scaler.scale_[1]

    print(f"CPU ≈ {alpha_C:.8f} * C + {gamma_n:.4f} * n + {intercept:.2f}")

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df[['RATE', 'NB_CLIENTS']])
    y = df['LOAD-50']
    model = LinearRegression().fit(X_scaled, y)
    print(f" (RATE)       = {model.coef_[0]:.4f}")
    print(f" (NB_CLIENTS) = {model.coef_[1]:.4f}")
    print(f"R             = {model.score(X_scaled, y):.4f}")

    alpha_C = model.coef_[0] / scaler.scale_[0]  # coefficient pour C en unités originales
    gamma_n = model.coef_[1] / scaler.scale_[1]  # coefficient pour n en unités originales

    intercept = model.intercept_ - model.coef_[0] * scaler.mean_[0] / scaler.scale_[0] \
                                - model.coef_[1] * scaler.mean_[1] / scaler.scale_[1]

    print(f"CPU ≈ {alpha_C:.8f} * C + {gamma_n:.4f} * n + {intercept:.2f}")


def perf_bar():
    profiling_data = {
        # "__memmove_ssse3": {
        #     "baseline_40": 26.01,
        #     "adaptive_40": 29.03,
        #     "baseline_200": 12.16,
        #     "adaptive_200": 50.05,
        # },
        "UDP lookup": {
            "baseline_40": 0.21,
            "adaptive_40": 0.36,
            "baseline_200": 5.90,
            "adaptive_200": 1.94,
        },
        "Ack aggr.": {
            "baseline_40": 2.20,
            "adaptive_40": 0.87,
            "baseline_200": 3.72,
            "adaptive_200": 1.65,
        },
        # "hashbrown::HashMap::insert": {
        #     "baseline_40": 2.74,
        #     "adaptive_40": 3.93,
        #     "baseline_200": 2.52,
        #     "adaptive_200": 1.38,
        # },
        "Recv pkt": {
            "baseline_40": 1.62,
            "adaptive_40": 0.62,
            "baseline_200": 2.15,
            "adaptive_200": 0.68,
        },
        "Ack process": {
            "baseline_40": 0.36,
            "adaptive_40": 0.25,
            "baseline_200": 0.80,
            "adaptive_200": 0.20,
        },
        "Tokio": {
            "baseline_40": 2.72,
            "adaptive_40": 1.86,
            "baseline_200": 2.01,
            "adaptive_200": 1.48,
        },
    }

    profiling = {
        # "tokio": {
        #     "baseline_40": 26.01 + 1.41 + 1.21 + 0.98 + 0.53,
        #     "baseline_200": 12.16 + 0.99 + 0.67,
        #     "adaptive_40": 29.03 + 1.82 + 1.4 + 0.75 + 0.7 + 0.65,
        #     "adaptive_200": 50.05 + 1.88 + 1.13 + 0.78 + 0.52,
        # },
        "UDP": {
            "baseline_40": 1.1 + 0.76,
            "baseline_200": 3.09 + 2.82 + 2.06 + 1.11 + 0.98 + 0.74 + 0.53,
            "adaptive_40": 0.58,
            "adaptive_200": 1.94,
        },
        "App": {
            "baseline_40": 3.57 + 0.88,
            "baseline_200": 3.04 + 1.53,
            "adaptive_40": 4.64 + 1.64 + 0.95,
            "adaptive_200": 2.15,
        },
        "Ack process": {
            "baseline_40": 2.74 + 1.27 + 0.87 + 0.61 + 0.55,
            "baseline_200": 3.72 + 0.8 + 0.8 + 0.67 + 0.59 + 0.54,
            "adaptive_40": 0.87,
            "adaptive_200": 1.65,
        },
        "QUIC Recv": {
            "baseline_40": 1.62 + 0.58 + 0.52,
            "baseline_200": 2.15 + 0.9 + 0.57,
            "adaptive_40": 0.62,
            "adaptive_200": 0.68,
        },
        "QUIC Send": {
            "baseline_40": 0.68 + 0.5,
            "baseline_200": 0.64 + 0.5,
            "adaptive_40": 0.79,
            "adaptive_200": 0.38,
        },
        "Other": {
            "baseline_40": 2.74 + 2.03 + 1.96 + 1.3, # hashmap insert
            "baseline_200": 2.52 + 1.58 + 1.55,
            "adaptive_40": 3.93 + 2.87 + 2.74 + 1.54,
            "adaptive_200": 1.38 + 1.18 + 1.14 + 0.75,
        }
    }
    # latexify(fig_height=FIG_HEIGHT * 0.8, nb_subplots_line=2, columns=1)
    latexify(fig_height=FIG_HEIGHT * 0.8)
    fig, ax = plt.subplots()

    df = pd.DataFrame(profiling)
    df_melted = df.reset_index().melt(id_vars="index", var_name="metric", value_name="cpu_pct")
    df_melted.rename(columns={"index": "condition"}, inplace=True)
    palette = sns.color_palette("colorblind")
    colors = [palette[3], palette[3], palette[0], palette[0]]
    a = sns.barplot(data=df_melted, x="metric", y="cpu_pct", hue="condition", ax=ax, palette=colors, hue_order=["baseline_40", "baseline_200", "adaptive_40", "adaptive_200"])
    ax.set_ylim((0, 20))
    for bar in a.containers:
        ax.bar_label(bar, fontsize=8, fmt="%.1f")
    
    alphas = [0.45, 0.9] * 2
    for i, patch in enumerate(ax.patches):
        print(i, patch.get_facecolor(), patch.get_x())
    for i, patch in enumerate(ax.patches[:20]):  # ignorer les patches de légende
        if not (6 <= i <= 11 or 18 <= i <= 23):
            r, g, b, _ = patch.get_facecolor()
            patch.set_facecolor((r, g, b, 0.5))
        #     patch.set_edgecolor((r, g, b, 0.5))
        # else:
        #     patch.set_edgecolor((r, g, b))

    ax.set_xlabel("")
    ax.set_xlim((-0.5, 5.5))
    ax.set_ylabel("CPU load [\%]")
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    ax.tick_params(axis='x', rotation=20)

    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    labels = [r"FCQUIC,$n=40$", r"FCQUIC,$n=200$", r"FCQUIC$_A$,$n=40$", r"FCQUIC$_A$,$n=200$"]

    legend = fig.legend(handles=h, ncols=2, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.9, 0.89), handlelength=1.5)  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    legend_handles = legend.legend_handles
    for i, handle in enumerate(legend_handles):
        if i in [0, 2]:  # FCQUIC n=40 et FCQUIC_A n=40
            r, g, b, _ = handle.get_facecolor()
            handle.set_facecolor((r, g, b, 0.5))
    
    put_shade(ax, xs = [0.5 + i for i in range(7)])

    plt.savefig("fr_profiling.pdf", bbox_inches="tight")


if __name__ == "__main__":
    # latexify(fig_height=FIG_HEIGHT, nb_subplots_line=2, columns=1)
    
    # By nb ctl.
    # dir_labels = get_directories("../scaling/tokio_tracing")
    # plot_busy_idle_compare(dir_labels)

    # dir_labels = get_directories("../scaling/tokio_tracing/by_recv")
    # plot_busy_idle_compare_by_recv(dir_labels)

    # dir_labels = get_directories("../scaling/tokio_tracing/by_nb_itd")
    # plot_busy_idle_itd(dir_labels)

    # ack_rate_cpu_load()

    test()

    # perf_bar()