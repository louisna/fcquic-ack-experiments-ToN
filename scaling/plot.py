import matplotlib.pyplot as plt
import seaborn as sns
import argparse
import pandas as pd
from utils import *
import os
from datetime import datetime
from matplotlib import ticker
from mpl_toolkits.axes_grid1 import make_axes_locatable
from matplotlib import lines


def read_csv_single(filename, filter_columns):
    data = pd.read_csv(filename)
    if len(filter_columns) == 0:
        return data
    else:
        for (filter_col_key, filter_col_val) in filter_columns:
            data = data[data[filter_col_key] == filter_col_val]
        return data
    

def parse_norm_results(root, by_lambda=False, by_nb_lossy=False):
    res = list()
    for subdir in os.listdir(root):
        for filename in os.listdir(os.path.join(root, subdir)):
            tab = filename.split("_")
            if len(tab) < 3: continue
            path = os.path.join(root, subdir, filename)
            nb_recv = int(tab[1])
            if by_lambda:
                lambda_val = int(tab[3].split(".")[0])
            if by_nb_lossy:
                lambda_val = int(tab[3].split(".")[0])
                if lambda_val > 0: continue
                nb_lossy_val = int(tab[5].split(".")[0])

            # Read the file and parse the completion time.
            with open(path) as fd:
                data = fd.read().strip().split("\n")
            # if nb_recv == 15:
            #     data = data[5:]
            start = None
            first_start = None
            for line in data:
                if not line.startswith("Proto Info"): continue
                tab = line.split(" ")
                if len(tab) < 5: continue

                # Also consider the first start we see.
                if tab[3].startswith("time>"):
                    date = datetime.strptime(tab[3].split(">")[1], "%H:%M:%S.%f")    
                    if first_start is None:
                        first_start = date

                if not ((tab[3] == "start" and tab[4] == "rx") or (tab[3] == "completed" and tab[4] == "rx")):
                    continue
                date = datetime.strptime(tab[2], "%H:%M:%S.%f")
                if first_start is None:
                    first_start = date

                if tab[3] == "start":
                    start = date
                else:
                    if start is None: continue
                    rct = (date - start).total_seconds() * 1000
                    rct_first_start = (date - first_start).total_seconds() * 1000
                    if by_lambda:
                        res.append((nb_recv, lambda_val, rct, rct_first_start))
                    elif by_nb_lossy:
                        res.append((nb_recv, nb_lossy_val, rct, rct_first_start))
                    else:
                        res.append((nb_recv, rct, rct_first_start))
                    break
    
    if by_lambda:
        columns = ["NB_CLIENTS", "POISSON", "RCT", "RCT-TOTAL"]
    elif by_nb_lossy:
        columns = ["NB_CLIENTS", "NB_IMPACTED_LOSS", "RCT", "RCT-TOTAL"]
    else:
        columns = ["NB_CLIENTS", "RCT", "RCT-TOTAL"]
    return pd.DataFrame(res, columns=columns)
                    


def plot_rct_cdf():
    data_uc = read_csv_single("res-25-11-test-fcquic-vs-quic.csv", filter_columns=[("PROTO", "QUIC")])
    data_uc["PROTO"] = "QUIC"

    data_fc_10 = read_csv_single("res-25-11-test-fcquic-vs-quic-2.csv", filter_columns=[])
    data_fc_10["PROTO"] = "FCQUIC-10"

    data_fc = read_csv_single("res-25-11-test-fcquic-vs-quic-timer-0.csv", filter_columns=[])
    data_fc["PROTO"] = "FCQUIC"

    data_norm = parse_norm_results("norm_result")
    data_norm["PROTO"] = "NORM"
    data_norm = data_norm[data_norm["NB_CLIENTS"] < 20]
    data_norm_2 = data_norm.copy()
    data_norm_2["RCT"] = data_norm["RCT-TOTAL"]
    data_norm_2["PROTO"] = "NORM-REAL"

    data_norm_80 = parse_norm_results("norm_result_4", by_lambda=True)
    data_norm_80["PROTO"] = "NORM"
    data_norm_80_sync = data_norm_80[data_norm_80["POISSON"] == 0]
    data_norm_80_sync["PROTO"] = "NORM-SYNC"
    data_norm_80_sync = data_norm_80_sync[data_norm_80_sync["NB_CLIENTS"] == 20]
    data_norm_80_sync["NB_CLIENTS"] = data_norm_80_sync["NB_CLIENTS"] * 4 / 3
    data_norm_80 = data_norm_80[data_norm_80["POISSON"] > 0]
    data_norm_80.loc[data_norm_80['NB_CLIENTS'] == 20, 'NB_CLIENTS'] = 17
    data_norm_80.loc[data_norm_80['NB_CLIENTS'] == 15, 'NB_CLIENTS'] = 20
    data_norm_80.loc[data_norm_80['NB_CLIENTS'] == 17, 'NB_CLIENTS'] = 15
    data_norm_80["NB_CLIENTS"] = data_norm_80["NB_CLIENTS"] * 4 / 3

    data_norm_80_2 = data_norm_80.copy()
    data_norm_80_2["RCT"] = data_norm_80_2["RCT-TOTAL"]
    data_norm_80_2["PROTO"] = "NORM-REAL"

    data_norm_sync = parse_norm_results("norm_result_sync")
    data_norm_sync["PROTO"] = "NORM-SYNC"
    data_norm_sync = data_norm_sync[data_norm_sync["NB_CLIENTS"] < 15]

    data_norm_sync_60 = parse_norm_results("norm_result_sync_2")
    data_norm_sync_60["PROTO"] = "NORM-SYNC"

    data_fc_sync = read_csv_single("res-26-11-fcquic-sync.csv", filter_columns=[])
    data_fc_sync["PROTO"] = "FCQUIC-SYNC"

    data_80_recv = read_csv_single("res-27-11-proto-80-recv.csv", filter_columns=[])
    data_80_recv["NB_CLIENTS"] = 80 / 3
    data_80_recv.loc[data_80_recv['TIMER'] == 10, 'PROTO'] = "FCQUIC-10"
    data_80_recv_1 = data_80_recv[data_80_recv["PROTO"] == "FCQUIC-10"]
    data_80_recv_2 = data_80_recv[data_80_recv["PROTO"] == "QUIC"]

    data_80_recv_fcquic = read_csv_single("res-08-12-test-fcquic-80-2.csv", filter_columns=[])
    data_80_recv_fcquic = data_80_recv_fcquic[data_80_recv_fcquic["NB_CLIENTS"] == 20]
    data_80_recv_fcquic.loc[data_80_recv_fcquic['TIMER'] == 10, 'PROTO'] = "FCQUIC-10"
    data_80_recv_fcquic.loc[data_80_recv_fcquic['TIMER'] == 0, 'PROTO'] = "FCQUIC"
    # data_80_recv_fcquic["PROTO"] = "FCQUIC"
    data_80_recv_fcquic["NB_CLIENTS"] *= 4 / 3

    data_80_recv_sync = read_csv_single("res-28-11-proto-80-recv-sync.csv", filter_columns=[])
    data_80_recv_sync["NB_CLIENTS"] = 80 / 3
    data_80_recv_sync.loc[data_80_recv_sync['TIMER'] == 10, 'PROTO'] = "FCQUIC-10"
    data_80_recv_sync = data_80_recv_sync[data_80_recv_sync["PROTO"] != "FCQUIC-10"]
    data_80_recv_sync.loc[data_80_recv_sync['PROTO'] == "FCQUIC", 'PROTO'] = "FCQUIC-SYNC"

    data_fcquic_sync_1 = read_csv_single("res-10-12-test-fcquic-sync-1.csv", filter_columns=[("PROTO", "FCQUIC")])
    data_fcquic_sync_1["PROTO"] = "FCQUIC-SYNC"
    
    df = pd.concat([data_uc, data_norm, data_fc, data_fc_10, data_80_recv_2, data_norm_80, data_80_recv_fcquic, data_norm_2, data_norm_80_2])
    df = df[df["RCT"].notnull()]
    df["RCT"] /= 1000
    df["EBW"] = 1000 * 8 / df["RCT"]
    df["NB_CLIENTS"] *= 3

    latexify(fig_height=FIG_HEIGHT, nb_subplots_line=2, columns=1)
    fig, ax = plt.subplots()

    put_shade(ax, xs = [0.5 + i for i in range(7)])

    palette = sns.color_palette("colorblind")
    palette = [palette[0], palette[1], palette[2], palette[3], "black"]
    a = sns.violinplot(df, x="NB_CLIENTS", y="EBW", hue="PROTO", ax=ax, density_norm="width", legend="auto", fill=False, palette=palette, hue_order=["QUIC", "NORM", "FCQUIC", "FCQUIC-10", "NORM-REAL"], cut=0)
    # a = sns.lineplot(df, x="NB_CLIENTS", y="RCT", hue="PROTO", ax=ax, legend="auto", color=sns.color_palette("colorblind"), style="PROTO", markers=True, markersize=MARKERSIZE, linewidth=LINEWIDTH)
    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    ax.grid(True, which="both")
    ax.set_axisbelow(True)
    ax.set_xlabel("Number of receivers")
    ax.set_ylabel("Goodput [Mbps]")
    ax.set_ylim((-1, 1050))
    # ax.set_yticks([0, 100, 300, 500, 1000])
    ax.set_yticks([i * 100 for i in range(11)])

    labels = ["QUIC", "NORM", "FCQUIC", r"FCQUIC$_{10}$", r"NORM$_{real}$"]
    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.91, 1.15))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    data_uc = data_uc[data_uc["RCT"].notnull()]
    data_uc["RCT"] /= 1000
    data_uc["EBW"] = 1000 * 8 / data_uc["RCT"]
    max_80 = data_uc[data_uc["NB_CLIENTS"] == 1]["EBW"].max()
    max_6 = data_uc[data_uc["NB_CLIENTS"] == 2]["EBW"].max()
    palette = sns.color_palette("colorblind")
    shift = 20
    arrowprops = dict(arrowstyle='->', color=palette[0])
    ax.annotate(rf"Max$ ={max_80:10.2f}$ Mbps", (-0.23, 900), (2.2, 900 - shift), arrowprops=arrowprops, color=palette[0])
    ax.annotate(rf"Max$ ={max_6:10.2f}$ Mbps", (1-0.23, 750), (3.2, 750 - shift), arrowprops=arrowprops, color=palette[0])

    plt.savefig("fr_ebw_total.pdf", bbox_inches="tight")

    # Repeat this plot but only with NORM and FCQUIC + sync.
    df_sync = pd.concat([data_norm, data_fc, data_norm_sync, data_fc_sync, data_80_recv_sync, data_norm_80, data_norm_80_sync, data_80_recv_fcquic, data_fcquic_sync_1, data_norm_sync_60, data_norm_2, data_norm_80_2])
    df_sync = df_sync[df_sync["RCT"].notnull()]
    df_sync["RCT"] /= 1000
    df_sync["EBW"] = 1000 * 8 / df_sync["RCT"]
    df_sync["NB_CLIENTS"] *= 3

    fig, ax = plt.subplots()

    put_shade(ax, xs = [0.5 + i for i in range(7)])

    palette = sns.color_palette("colorblind")
    palette = [palette[1], "black", palette[2], palette[4], palette[7]]
    a = sns.violinplot(df_sync, x="NB_CLIENTS", y="EBW", hue="PROTO", ax=ax, density_norm="width", legend="auto", fill=False, palette=palette, hue_order=["NORM", "NORM-REAL", "FCQUIC", "NORM-SYNC", "FCQUIC-SYNC"], )
    # a = sns.lineplot(df, x="NB_CLIENTS", y="RCT", hue="PROTO", ax=ax, legend="auto", color=sns.color_palette("colorblind"), style="PROTO", markers=True, markersize=MARKERSIZE, linewidth=LINEWIDTH)
    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    ax.grid(True, which="both")
    ax.set_axisbelow(True)
    ax.set_xlabel("Number of receivers")
    ax.set_ylabel("Goodput [Mbps]")
    ax.set_yticks([i * 100 for i in range(9)])

    labels = ["NORM", r"NORM$_{real}$", "FCQUIC", r"NORM$_{sync}$", r"FCQUIC$_{sync}$"]
    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.91, 1.15))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    plt.savefig("fr_ebw_sync_total.pdf", bbox_inches="tight")

    # Second plot, the CDF of the RCT for 80 receivers.
    latexify(fig_height=FIG_HEIGHT * 0.8, nb_subplots_line=2, columns=1)
    fig, ax = plt.subplots()

    df_60 = df[df["NB_CLIENTS"] == 60]
    palette = sns.color_palette("colorblind")
    palette = [palette[0], palette[1], palette[2], palette[3], "black"]
    a = sns.ecdfplot(df_60, x="EBW", hue="PROTO", palette=palette, ax=ax, hue_order=["QUIC", "NORM", "FCQUIC", "FCQUIC-10", "NORM-REAL"])
    for lines, linestyle, legend_handle in zip(ax.lines[::-1], LINESTYLES, ax.legend_.legend_handles):
        lines.set_linestyle(linestyle)
        lines.set_linewidth(LINEWIDTH)
        legend_handle.set_linestyle(linestyle)
        legend_handle.set_linewidth(LINEWIDTH)

    h = ax.legend_.legend_handles
    a.legend_.remove()

    labels = ["QUIC", "NORM", "FCQUIC", r"FCQUIC$_{10}$", r"NORM$_{real}$"]
    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.923, 1.2))  # , bbox_to_anchor=(1, 1.05)  # (0.915, 1.12)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    ax.set_xlabel("Effective bandwidth [Mbps]")
    ax.xaxis.set_label_coords(0.4,-0.2)
    ax.set_ylabel("CDF")
    ax.grid(True)
    ax.set_axisbelow(True)

    plt.savefig("fr_ebw_ecdf_80.pdf", bbox_inches="tight")

    # Third plot: the same as the first but in lineplot.
    latexify(fig_height=FIG_HEIGHT * 0.8, nb_subplots_line=2, columns=1)
    fig, ax = plt.subplots()

    df["EBW-TIMES-CLIENT"] = df["EBW"] * df["NB_CLIENTS"] / 1000

    a = sns.lineplot(df, x="NB_CLIENTS", y="EBW-TIMES-CLIENT", hue="PROTO", ax=ax, palette=palette, hue_order=["QUIC", "NORM", "FCQUIC", "FCQUIC-10", "NORM-REAL"], style="PROTO", markers=True, markersize=MARKERSIZE, linewidth=2)
    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    ax.grid(True, which="both")
    ax.set_axisbelow(True)
    ax.set_xlabel("Number of receivers")
    ax.set_ylabel("Cumulated\nGoodput [Gbps]")
    # ax.set_yticks([0, 100, 300, 500, 1000])

    labels = ["QUIC", "NORM", "FCQUIC", r"FCQUIC$_{10}$", r"NORM$_{real}$"]
    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.91, 1.2))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    plt.savefig("fr_ebw_lineplot_total.pdf", bbox_inches="tight")

    # Fourth plot: The number of receivers who correctly finished for each protocol.
    latexify(fig_height=FIG_HEIGHT, nb_subplots_line=2, columns=1)
    fig, ax = plt.subplots()

    df_by_client = df.groupby(["NB_CLIENTS", "PROTO"]).size()
    print(df_by_client)


def plot_throughput():
    data_uc = read_csv_single("res-25-11-test-fcquic-vs-quic.csv", filter_columns=[("PROTO", "QUIC")])
    data_uc["PROTO"] = "QUIC"

    data_fc_10 = read_csv_single("res-25-11-test-fcquic-vs-quic-2.csv", filter_columns=[])
    data_fc_10["PROTO"] = "FCQUIC-10"

    data_fc = read_csv_single("res-25-11-test-fcquic-vs-quic-timer-0.csv", filter_columns=[])
    data_fc["PROTO"] = "FCQUIC"
    data_fc = data_fc[data_fc["NB_CLIENTS"] != 20]
    data_fc = data_fc[data_fc["run_index"] < 25]

    data_norm = read_csv_single("res-25-11-test-norm-2.csv", filter_columns=[])
    data_norm["PROTO"] = "NORM"
    data_norm["UC-RATE-ALL"] = 0

    data_80_recv = read_csv_single("res-27-11-proto-80-recv.csv", filter_columns=[])
    data_80_recv["NB_CLIENTS"] = 80 / 3
    data_80_recv.loc[data_80_recv['TIMER'] == 10, 'PROTO'] = "FCQUIC-10"
    data_80_recv = data_80_recv[data_80_recv["PROTO"] != "FCQUIC"]

    data_80_recv_fcquic = read_csv_single("res-08-12-test-fcquic-80-2.csv", filter_columns=[("TIMER", 0)])
    data_80_recv_fcquic["PROTO"] = "FCQUIC"
    # data_80_recv_fcquic.loc[data_80_recv_fcquic['TIMER'] == 10, 'PROTO'] = "FCQUIC-10"
    # data_80_recv_fcquic = data_80_recv_fcquic[data_80_recv_fcquic["PROTO"] != "FCQUIC-10"]
    data_80_recv_fcquic["NB_CLIENTS"] *= 4 / 3
    data_80_recv_fcquic = data_80_recv_fcquic[data_80_recv_fcquic["run_index"] < 25]
    
    # df = pd.concat([data_uc, data_norm, data_fc, data_fc_10, data_80_recv])
    df = pd.concat([data_uc, data_norm, data_fc, data_fc_10, data_80_recv, data_80_recv_fcquic])
    df["NB_CLIENTS"] *= 3

    # df = df.groupby(["PROTO", "NB_CLIENTS"]).head(35).reset_index(drop=True)

    df_mc = df[df["MC-RATE-SUM"].notnull()]
    df_uc_down = df[df["UC-RATE-ALL"].notnull()]
    df_uc_up = df[df["CLIENT-RATE-SUM"].notnull()]

    df_mc["MC-RATE-SUM"] /= 1000000000
    df_uc_down["UC-RATE-ALL"] /= 1000000000
    df_uc_up["CLIENT-RATE-SUM"] /= 1000000

    print(df_uc_up[df_uc_up["PROTO"] == "FCQUIC-10"]["CLIENT-RATE-SUM"].mean(), df_uc_up[df_uc_up["PROTO"] == "NORM"]["CLIENT-RATE-SUM"].mean())

    latexify(fig_height=FIG_HEIGHT * 1.5, nb_subplots_line=2, columns=1)
    fig, axs = plt.subplots(3, 1, sharex=True)

    for ax in axs:
        put_shade(ax, xs = [0.5 + i for i in range(7)])

    palette = sns.color_palette("colorblind")
    sns.violinplot(df_mc, x="NB_CLIENTS", y="MC-RATE-SUM", hue="PROTO", ax=axs[0], legend=False, palette=palette, cut=0, fill=False)
    sns.violinplot(df_uc_down, x="NB_CLIENTS", y="UC-RATE-ALL", hue="PROTO", ax=axs[1], legend=False, palette=palette, cut=0, fill=False)
    a = sns.violinplot(df_uc_up, x="NB_CLIENTS", y="CLIENT-RATE-SUM", hue="PROTO", ax=axs[2], legend="auto", palette=palette, cut=0, fill=False)

    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    labels = ["QUIC", "NORM", "FCQUIC", r"FCQUIC$_{10}$"]
    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.9, 1.0))  # , (0.91, 1.0)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    # nticks = 2
    # maj_loc = ticker.LogLocator(numticks=nticks)
    # min_loc = ticker.LogLocator(subs='all', numticks=9)
    # axs[1].yaxis.set_major_locator(maj_loc)
    # axs[1].yaxis.set_minor_locator(min_loc)
    # # axs[1].yaxis.set_major_formatter(ScalarFormatterForceFormat())
    # axs[1].set_yticks([10, 1, 0.1, 0.01, 0.001, 0.0001])
    # axs[1].set_yticklabels(["10.0", "", "", "0.01", "", ""])

    axs[0].set_yticks([0, 5, 10, 15, 20, 25])
    axs[2].set_yticks([i * 200 for i in range(4)])
    axs[1].set_yticks([0, 2, 4, 6, 8])

    axs[0].set_ylabel("MC\n[Gbps]")
    axs[1].set_ylabel(r"S$\rightarrow$R" + "\n[Gbps]")
    axs[2].set_ylabel(r"R$\rightarrow$S" + "\n[Mbps]")
    axs[2].set_xlabel("Number of receivers")

    for ax in axs:
        ax.grid()
        ax.set_axisbelow(True)

    plt.savefig("fr_throughput.pdf", bbox_inches="tight")

    # Plot the number of drops.
    latexify(fig_height=FIG_HEIGHT, nb_subplots_line=2, columns=1)
    fig, axs = plt.subplots(3, 1, sharex=True)

    df_drop = df[df["PROXY-DROPPED"].notnull()]
    df_txdrop = df[df["PROXY-TXDROPPED"].notnull()]
    df_clientdrop = df[df["PROXY-TX-DROPPED-CLIENTIO"].notnull()]

    sns.barplot(df_drop, x="NB_CLIENTS", y="PROXY-DROPPED", hue="PROTO", ax=axs[0])
    sns.barplot(df_txdrop, x="NB_CLIENTS", y="PROXY-TXDROPPED", hue="PROTO", ax=axs[1])
    sns.barplot(df_clientdrop, x="NB_CLIENTS", y="PROXY-TX-DROPPED-CLIENTIO", hue="PROTO", ax=axs[2])

    plt.savefig("drops.pdf", bbox_inches="tight")


def plot_ebw_by_poisson():
    data_fc = read_csv_single("res-27-11-poisson-fcquic.csv", filter_columns=[])
    data_fc["PROTO"] = "FCQUIC"
    print(data_fc)

    data_uc = read_csv_single("res-27-11-poisson-quic.csv", filter_columns=[])
    data_uc["PROTO"] = "QUIC"

    data_norm = parse_norm_results("norm_result_lambda", by_lambda=True)
    data_norm["PROTO"] = "NORM"

    df = pd.concat([data_uc, data_norm, data_fc])
    df = df[df["RCT"].notnull()]
    df["RCT"] /= 1000
    df["EBW"] = 1000 * 8 / df["RCT"]

    latexify(fig_height=FIG_HEIGHT * 0.8, nb_subplots_line=2, columns=1)
    fig, ax = plt.subplots()

    put_shade(ax, xs = [0.5 + i for i in range(6)])

    labels = ["QUIC", "NORM", "FCQUIC"]
    a = sns.violinplot(df, x="POISSON", y="EBW", hue="PROTO", ax=ax, density_norm="width", legend="auto", fill=False, palette=sns.color_palette("colorblind"), cut=0, hue_order=labels)
    # a = sns.lineplot(df, x="NB_CLIENTS", y="RCT", hue="PROTO", ax=ax, legend="auto", color=sns.color_palette("colorblind"), style="PROTO", markers=True, markersize=MARKERSIZE, linewidth=LINEWIDTH)
    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    ax.grid(True, which="both")
    ax.set_axisbelow(True)
    ax.set_xlabel(r"Average number of receivers per second ($\lambda$)")
    ax.set_ylabel("Goodput [Mbps]")
    ax.set_ylim((-1, 500))

    data_uc = data_uc[data_uc["RCT"].notnull()]
    data_uc["RCT"] /= 1000
    data_uc["EBW"] = 1000 * 8 / data_uc["RCT"]
    max_value = data_uc[data_uc["POISSON"] == 1]["EBW"].max()

    palette = sns.color_palette("colorblind")
    shift = 20
    arrowprops = dict(arrowstyle='->', color=palette[0])
    ax.annotate("Max=\n" + rf"${int(max_value)}$" + " Mbps", (-0.2, 150), (-0.45, 10), color=palette[0])
    ax.annotate("", (-0.15, 460), (0.35, 50), arrowprops=arrowprops)

    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.9, 0.88))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    plt.savefig("fr_ebw_lambda.pdf", bbox_inches="tight")


def plot_nb_ctl():
    # df = read_csv_single("res-29-11-nb-ctl.csv", filter_columns=[])
    df = read_csv_single("res-09-12-test-itd-ctl.csv", filter_columns=[])
    df = df[df["RCT"].notnull()]
    df["RCT"] /= 1000
    df["EBW"] = 1000 * 8 / df["RCT"]
    df["PROTO"] = "FCQUIC"

    df2 = read_csv_single("res-09-12-test-itd-ctl-10-3.csv", filter_columns=[("TIMER", 10)])
    df2 = df2[df2["RCT"].notnull()]
    df2["RCT"] /= 1000
    df2["EBW"] = 1000 * 8 / df2["RCT"]
    df2["PROTO"] = "FCQUIC-10"

    df3 = read_csv_single("res-10-12-test-fcquic-10-ctl-itd-2.csv", filter_columns=[("NB_CONTROLLERS", 32)])
    df3 = df3[df3["RCT"].notnull()]
    df3["RCT"] /= 1000
    df3["EBW"] = 1000 * 8 / df3["RCT"]
    df3["PROTO"] = "FCQUIC-10"

    df_total = pd.concat([df, df2, df3])

    latexify(fig_height=FIG_HEIGHT * 0.8, nb_subplots_line=2, columns=1)
    fig, ax = plt.subplots()

    palette = sns.color_palette("colorblind")
    put_shade(ax, xs = [0.5 + i for i in range(10)])
    a = sns.violinplot(df_total, x="NB_CONTROLLERS", y="EBW", hue="PROTO", ax=ax, cut=0, fill=False, density_norm="width", palette=palette[2:])

    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    labels = ["FCQUIC", r"FCQUIC$_{10}$"]
    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.57, 0.35))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    ax.set_xlabel("Number of intermediate layers")
    ax.set_ylabel("Goodput [Mbps]")
    ax.grid(True)
    ax.set_axisbelow(True)
    ax.set_ylim((-1, 400))

    ax.set_yticks([0, 100, 200, 300, 400])

    plt.savefig("fr_nb_ctl.pdf", bbox_inches="tight")

    latexify(fig_height=FIG_HEIGHT * 0.8, nb_subplots_line=2, columns=1)
    fig, ax = plt.subplots()

    put_shade(ax, xs = [0.5 + i for i in range(10)])

    df = read_csv_single("res-09-12-test-itd-ctl.csv", filter_columns=[])
    df = df[df["OVERHEAD"].notnull()]
    df["OVERHEAD"] /= 1000000
    df["PROTO"] = "FCQUIC"
    df = df[df["run_index"] < 70]

    # df2 = read_csv_single("res-28-11-nb-ctl-3.csv", filter_columns=[])
    df2 = read_csv_single("res-09-12-test-itd-ctl-10-3.csv", filter_columns=[("TIMER", 10)])
    df2 = df2[df2["OVERHEAD"].notnull()]
    df2["OVERHEAD"] /= 1000000
    df2["PROTO"] = "FCQUIC-10"
    df2 = df2[df2["run_index"] < 70]
    df_total = pd.concat([df, df2])

    a = sns.violinplot(df_total, x="NB_CONTROLLERS", y="OVERHEAD", hue="PROTO", ax=ax, color=palette, cut=0, fill=False, density_norm="width", palette=palette[2:], log_scale=True)
    # a = sns.lineplot(df_total, x="NB_CONTROLLERS", y="OVERHEAD", hue="PROTO", ax=ax)
    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    labels = ["FCQUIC", r"FCQUIC$_{10}$"]
    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.9, 0.32))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    ax.set_xlabel("Number of intermediate layers")
    ax.set_ylabel("Latency [ms]")
    nticks = 9
    maj_loc = ticker.LogLocator(numticks=nticks)
    min_loc = ticker.LogLocator(subs='all', numticks=nticks)
    ax.yaxis.set_major_locator(maj_loc)
    ax.yaxis.set_minor_locator(min_loc)
    ax.grid(True, which="both")
    # ax.grid(True)
    # ax.set_axisbelow(True)

    plt.savefig("fr_nb_ctl_overhead.pdf", bbox_inches="tight")

    df_mc = df_total[df_total["MC-RATE-SUM"].notnull()]
    df_uc_down = df_total[df_total["UC-RATE-SUM"].notnull()]
    df_uc_up = df_total[df_total["CLIENT-RATE-SUM"].notnull()]

    df_mc["MC-RATE-SUM"] /= 1000000000
    df_uc_down["UC-RATE-SUM"] /= 1000000000
    df_uc_up["CLIENT-RATE-SUM"] /= 1000000

    latexify(fig_height=FIG_HEIGHT * 1.5, nb_subplots_line=2, columns=1)
    fig, axs = plt.subplots(3, 1, sharex=True)

    palette = sns.color_palette("colorblind")
    sns.violinplot(df_mc, x="NB_CONTROLLERS", y="MC-RATE-SUM", hue="PROTO", ax=axs[0], legend=False, palette=palette, cut=0, fill=False)
    sns.violinplot(df_uc_down, x="NB_CONTROLLERS", y="UC-RATE-SUM", hue="PROTO", ax=axs[1], legend=False, palette=palette, cut=0, fill=False)
    a = sns.violinplot(df_uc_up, x="NB_CONTROLLERS", y="CLIENT-RATE-SUM", hue="PROTO", ax=axs[2], legend="auto", palette=palette, cut=0, fill=False)

    h = axs[2].legend_.legend_handles
    a.legend_.remove()

    labels = ["QUIC", "NORM", "FCQUIC", r"FCQUIC$_{10}$"]
    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.91, 1.0))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    axs[0].set_yticks([0, 10, 20])
    axs[2].set_yticks([0, 200, 400])
    axs[1].set_yticks([0, 3, 6])

    axs[0].set_ylabel("MC\n[Gbps]")
    axs[1].set_ylabel(r"S$\rightarrow$R" + "\n[Gbps]")
    axs[2].set_ylabel(r"R$\rightarrow$S" + "\n[Mbps]")
    axs[2].set_xlabel("Number of receivers")

    for ax in axs:
        ax.grid()
        ax.set_axisbelow(True)

    plt.savefig("fr_throughput_nb_ctl.pdf", bbox_inches="tight")
    


def plot_smoothed_rtt_nb_ctl():

    all_df = list()

    roots = ["sqlog/ctl-layers/timer-0", "sqlog/ctl-layers/timer-10"]
    labels = ["FCQUIC", "FCQUIC-10"]
    filter = "sqlog.csv"
    for root, label in zip(roots, labels):
        for filename in os.listdir(root):
            if not filename[-len(filter):] == filter: continue
            path = os.path.join(root, filename)
            data = pd.read_csv(path)
            nb = filename.split("-")[3].split(".")[0]
            data["NB_CONTROLLERS"] = int(nb)
            data["PROTO"] = label
            data = data[data["time"] < 20000]
            data = data[data["time"] > 3000]
            all_df.append(data)
    
    df = pd.concat(all_df)
    df = df[df["rtt_variance"].notnull()]

    latexify(fig_height=FIG_HEIGHT * 0.67, nb_subplots_line=2, columns=1)
    fig, ax = plt.subplots()

    # a = sns.violinplot(df, x="NB_CONTROLLERS", y="smoothed_rtt", hue="PROTO", ax=ax, cut=0, fill=False, density_norm="width", palette=sns.color_palette("colorblind"))
    a = sns.lineplot(df, x="NB_CONTROLLERS", y="rtt_variance", hue="PROTO", ax=ax)
    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    labels = ["FCQUIC", r"FCQUIC$_{10}$"]
    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=l, bbox_to_anchor=(0.91, 1.12))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    # ax.set_ylim((0, 50))

    ax.set_xlabel("Number of intermediate layers")
    ax.set_ylabel("Smoothed RTT [ms]")
    ax.grid(True)
    plt.savefig("nb-ctl-rtt.pdf", bbox_inches="tight")


def plot_by_block():
    df = read_csv_single("res-29-11-blocksize-2.csv", filter_columns=[])
    df["PROTO"] = "FCQUIC"
    df_10 = read_csv_single("res-29-11-blocksize-10.csv", filter_columns=[])
    df_10["PROTO"] = "FCQUIC-10"

    df_th = theoretical_block_size()
    df_th["PROTO"] = "Theoretical"
    df_th = df_th[df_th["RCT"].notnull()]
    df_th["RCT"] /= 1000
    df_th["BLOCKSIZE"] /= 1000000
    
    df = pd.concat([df, df_10])
    df = df[df["RCT"].notnull()]
    df["RCT"] /= 1000
    df["BLOCKSIZE"] /= 1000000

    latexify(fig_height=FIG_HEIGHT * 0.8, nb_subplots_line=2, columns=1)
    fig, ax = plt.subplots()

    put_shade(ax, xs = [0.5 + i for i in range(6)])

    df_th = df_th[df_th["ALPHA"] != 0.25]
    df_th = df_th[df_th["ALPHA"] != 0.75]

    df_5 = df_th[df_th["ALPHA"] == 0.5]
    df_0 = df_th[df_th["ALPHA"] == 0.0]
    df_1 = df_th[df_th["ALPHA"] == 1]
    
    color = COLORS_SEQUENTIAL_3[0]
    alpha=0.15
    b = sns.lineplot(df_5, x="BLOCKSIZE_INDEX", y="RCT", ax=ax, drawstyle="steps-pre", color=color, label="Theoretical", errorbar=None)
    c = sns.lineplot(df_0, x="BLOCKSIZE_INDEX", y="RCT", ax=ax, drawstyle="steps-pre", color=color, alpha=alpha)
    d = sns.lineplot(df_1, x="BLOCKSIZE_INDEX", y="RCT", ax=ax, drawstyle="steps-pre", color=color, alpha=alpha)
    lines = d.get_lines()
    ax.fill_between(lines[1].get_xdata(), lines[1].get_ydata(), lines[2].get_ydata(), color=color, alpha=alpha, step="pre")

    palette = sns.color_palette("colorblind")
    palette = [palette[2], palette[3]]
    a = sns.violinplot(df, x="BLOCKSIZE", y="RCT", hue="PROTO", ax=ax, cut=0, fill=False, density_norm="width", palette=palette)
    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    color = COLORS_SEQUENTIAL_3[0]
    arrowprops = dict(arrowstyle='->', color=color)
    ax.annotate(r"$\alpha=0$", (4.6, 22), (4.7, 5), arrowprops=arrowprops, color=color)
    ax.annotate(r"$\alpha=1$", (4.6, 43.5), (3.8, 55), arrowprops=arrowprops, color=color)

    labels = ["Theoretical", "FCQUIC", r"FCQUIC$_{10}$"]
    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.785, 1.10))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)
    ax.set_ylim((0, 70))

    ax.set_xlabel("Block size [MB]")
    ax.set_ylabel("Download time [s]")
    ax.yaxis.set_label_coords(-0.06,0.45)
    ax.grid(True)
    plt.savefig("fr_blocksize.pdf", bbox_inches="tight")


def plot_by_loss():
    df = read_csv_single("res-01-12-test-loss-quic.csv", filter_columns=[])
    df["PROTO"] = "FCQUIC"
    # df2 = read_csv_single("res-29-11-test-loss-quic.csv", filter_columns=[])
    # df2["PROTO"] = "QUIC"
    # df = pd.concat([df, df2])

    df = df[df["RCT"].notnull()]
    df["RCT"] /= 1000
    df["EBW"] = 1000 * 8 / df["RCT"]

    latexify(fig_height=FIG_HEIGHT * 0.67, nb_subplots_line=2, columns=1)
    fig, ax = plt.subplots()

    put_shade(ax, xs = [0.5 + i for i in range(3)])

    palette = sns.color_palette("colorblind")
    a = sns.violinplot(df, x="LOSS", y="EBW", hue="PROTO", ax=ax, cut=0, fill=False, density_norm="width", palette=palette)
    h, l = a.get_legend_handles_labels()
    # a.legend_.remove()

    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=l, bbox_to_anchor=(0.9, 0.88))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    ax.set_xlabel("Loss [\%]")
    ax.set_ylabel("Goodput [Mbps]")
    ax.grid(True)
    plt.savefig("losses.pdf", bbox_inches="tight")

    fig, axs = plt.subplots(3, 1, sharex=True)

    df_mc = df[df["MC-RATE-SUM"].notnull()]
    df_uc_down = df[df["UC-RATE-SUM"].notnull()]
    df_uc_up = df[df["CLIENT-RATE-SUM"].notnull()]
    sns.violinplot(df_mc, x="LOSS", y="MC-RATE-SUM", hue="PROTO", ax=axs[0], legend=False, palette=palette, cut=0, fill=False)
    sns.violinplot(df_uc_down, x="LOSS", y="UC-RATE-SUM", hue="PROTO", ax=axs[1], legend=False, palette=palette, cut=0, fill=False)
    a = sns.violinplot(df_uc_up, x="LOSS", y="CLIENT-RATE-SUM", hue="PROTO", ax=axs[2], legend="auto", palette=palette, cut=0, fill=False)
    h, l = a.get_legend_handles_labels()
    # a.legend_.remove()

    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=l, bbox_to_anchor=(0.91, 1.12))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    ax.set_xlabel("Loss [\%]")
    ax.set_ylabel("Goodput [Mbps]")
    ax.grid(True)
    plt.savefig("losses-throughput.pdf", bbox_inches="tight")


def theoretical_block_size():
    bw = 22000  # Mbps
    block_sizes = [10, 50, 100, 200, 500, 1000]
    nb_recv = 60
    file_size = 1000

    res = list()
    for index_block, block_size in enumerate(block_sizes):
        bw_recv = bw / nb_recv

        block_duration = block_size * 8 / bw_recv

        transfer_duration = file_size * 8 / bw_recv

        # Add lowest, highest, and median.
        for ratio in [0, 0.25, 0.5, 0.75, 1]:
            duration = block_duration * ratio + transfer_duration
            res.append((block_size * 1000000, duration * 1000, ratio, index_block + 0.5))
            print(f"Add value {index_block + 0.5} and RCT={duration} for block size={block_size} adn alpha={ratio}")
            if index_block == 0:
                res.append((block_size * 1000000, duration * 1000, ratio, index_block - 0.5))
    

    latexify(fig_height=FIG_HEIGHT * 0.67, nb_subplots_line=2, columns=1)
    fig, ax = plt.subplots()

    df = pd.DataFrame(res, columns=["BLOCKSIZE", "RCT", "ALPHA", "BLOCKSIZE_INDEX"])

    return df


def parse_unparsed_data(filename):
    print(filename)
    with open(filename) as fd:
        data = fd.read().strip()
    tab = data.split("=")
    params = {i[0]: i[1] for i in map(lambda v: v.split(":"), tab[0].split(","))}
    values = tab[1].split("},{")
    v = dict()
    for val in values:
        tab = val.split(":")
        if len(tab[1]) == 0: continue
        if tab[1][-1] == "}": tab[1] = tab[1][:-1]
        name = tab[0]
        if name[0] == "{":
            name = name[1:]
        values = [float(i) for i in tab[1].split(",")]
        v[name] = values
    
    # Pad the shortest lists.
    max_len = 0
    for value in v.values():
        max_len = max(max_len, len(value))
    
    for k in v:
        if len(v[k]) < max_len:
            v[k] += [0] * (max_len - len(v[k]))

    df = pd.DataFrame(v)
    return df


def plot_throughput_line():
    df = read_csv_single("res-01-12-test-loss-quic-time.csv", filter_columns=[])

    lowest_time = df["time"].min()
    df["time"] -= lowest_time

    df_mc = df[df["MC-RATE"].notnull()]
    df_uc_down = df[df["UC-RATE"].notnull()]

    df_mc["RATE"] = df_mc["MC-RATE"] / 1000000000
    df_uc_down["RATE"] = df_uc_down["UC-RATE"] / 1000000000
    df_mc["TYPE"] = "MC"
    df_uc_down["TYPE"] = "UC"
    df = pd.concat([df_mc, df_uc_down])
    df = df[df["time"] < 140]

    latexify(fig_height=FIG_HEIGHT * 0.67, nb_subplots_line=1, columns=1)
    fig, ax = plt.subplots()

    divider = make_axes_locatable(ax)
    ax2 = divider.new_vertical(size="100%", pad=0.1)
    fig.add_axes(ax2)

    # From https://matplotlib.org/examples/pylab_examples/broken_axis.html
    d = .015  # how big to make the diagonal lines in axes coordinates
    # arguments to pass to plot, just so we don't keep repeating them
    kwargs = dict(transform=ax2.transAxes, color='k', clip_on=False)
    ax2.plot((-d, +d), (-d, +d), **kwargs)        # top-left diagonal
    ax2.plot((1 - d, 1 + d), (-d, +d), **kwargs)  # top-right diagonal

    kwargs.update(transform=ax.transAxes)  # switch to the bottom axes
    ax.plot((-d, +d), (1 - d, 1 + d), **kwargs)  # bottom-left diagonal
    ax.plot((1 - d, 1 + d), (1 - d, 1 + d), **kwargs)  # bottom-right diagonal

    ax.spines['top'].set_visible(False)
    ax2.tick_params(bottom=False, labelbottom=False)
    ax2.spines['bottom'].set_visible(False)


    palette = sns.color_palette("colorblind")
    sns.lineplot(df, x="time", y="RATE", hue="TYPE", ax=ax, legend=False, palette=palette, style="TYPE", hue_order=["UC", "MC"], style_order=["UC", "MC"])
    a = sns.lineplot(df, x="time", y="RATE", hue="TYPE", ax=ax2, legend="auto", palette=palette, style="TYPE", hue_order=["UC", "MC"], style_order=["UC", "MC"])
    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    labels = ["Unicast", "Multicast"]
    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.91, 1.12))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    ax.set_xlabel("Time [s]")
    ax.set_ylabel("Throughput\n[Gbps]")
    ax.grid(True)
    ax.set_axisbelow(True)
    ax.set_ylim((-0.01, 0.6))
    ax2.grid(True)
    ax2.set_axisbelow(True)
    ax2.set_ylim((3, 8))
    ax2.set_ylabel("")
    ax.yaxis.set_label_coords(-0.16,1.02)

    plt.savefig("throughput-fb.pdf", bbox_inches="tight")

    # Plot goodput.
    df_fc = parse_unparsed_data("unparsed_results/loss-5-fcquic.txt")
    df_fc["PROTO"] = "FCQUIC"
    df_fc["RCT"] = 1000 * 8 * 1000000000 * 60 / (df_fc["MC-RATE-SUM"])
    df_fc_fb = parse_unparsed_data("unparsed_results/loss-5-fcquic-fb.txt")
    df_fc_fb["PROTO"] = "FCQUIC-FB"
    df_uc = parse_unparsed_data("unparsed_results/loss-5-quic.txt")
    df_uc["PROTO"] = "QUIC"

    df = pd.concat([df_fc, df_fc_fb, df_uc])

    latexify(fig_height=FIG_HEIGHT * 0.67, nb_subplots_line=1, columns=1)
    fig, ax = plt.subplots()

    df = df[df["RCT"].notnull()]
    df = df[df["RCT"] != 0]
    df["RCT"] /= 1000
    df["EBW"] = 1000 * 8 / df["RCT"]

    sns.violinplot(df, x="PROTO", y="EBW", ax=ax, fill=False, cut=0, palette=palette, density_norm="width")

    ax.set_xlabel("")
    ax.set_ylabel("Goodput [Mbps]")
    ax.grid(True)
    ax.set_axisbelow(True)
    ax.set_ylim((-3, 205))
    plt.xticks(rotation=10)
    ax.set_xticklabels(["FCQUIC", r"FCQUIC$_{FB}$", "QUIC"])

    plt.savefig("ebw-loss.pdf", bbox_inches="tight")


def plot_violin_description():
    latexify(fig_height=FIG_HEIGHT, nb_subplots_line=1, columns=1)
    fig, ax = plt.subplots()

    df = sns.load_dataset("titanic")
    df = df["age"]
    for i in range(10):
        df.loc[-1] = df.min() - 1
    ymin = df.min()
    ymax = df.max()
    ymedian = df.median()
    yq25 = df.quantile(0.25)
    yq75 = df.quantile(0.75)
    iqr = yq75 - yq25
    lower_1 = yq25 - 1.1 * iqr
    upper_1 = yq75 + 1.5 * iqr

    sns.violinplot(y=df, ax=ax, cut=0, fill=False)

    ax.set_yticks([])
    ax.set_xticks([])
    ax.set_ylabel("")
    ax.axis("off")

    shift = 2
    x_label = 0.5
    arrow_end = 0.025
    arrowprops = dict(arrowstyle='->')

    # Annotate the graph.
    ax.annotate("Minimum", (arrow_end - 0.025, ymin), (x_label, ymin - shift), arrowprops=arrowprops)
    ax.annotate("Maximum", (arrow_end - 0.025, ymax), (x_label, ymax - shift), arrowprops=arrowprops)
    ax.annotate("Median", (arrow_end, ymedian), (x_label + 0.15, ymedian - shift), arrowprops=arrowprops)
    ax.annotate(r"$q_{25}$", (arrow_end, yq25), (x_label, yq25 - shift), arrowprops=arrowprops)
    ax.annotate(r"$q_{75}$", (arrow_end, yq75), (x_label, yq75 - shift), arrowprops=arrowprops)
    ax.annotate(r"$q_{25} - 1.5 \times (q_{75}-q_{25})$", (arrow_end - 0.025, lower_1), (x_label, lower_1 - shift), arrowprops=arrowprops)
    ax.annotate(r"$q_{75} + 1.5 \times (q_{75}-q_{25})$", (arrow_end - 0.025, upper_1), (x_label, upper_1 - shift), arrowprops=arrowprops)
    ax.annotate("Density", (arrow_end + 0.065, yq75 + 7), (x_label, yq75 + 7 - shift), arrowprops=dict(arrowstyle="-"))
    

    ax.set_xlim(-0.5, 1.25)
    
    plt.savefig("fr_violin_description.pdf", bbox_inches="tight")


def plot_loss_related():
    data_fc = read_csv_single("res-08-12-test-loss-fcquic.csv", filter_columns=[])
    data_fc.loc[data_fc['NB_IMPACTED_LOSS'] == 2, 'NB_IMPACTED_LOSS'] = 9
    data_fc.loc[data_fc['NB_IMPACTED_LOSS'] == 3, 'NB_IMPACTED_LOSS'] = 2
    data_fc.loc[data_fc['NB_IMPACTED_LOSS'] == 9, 'NB_IMPACTED_LOSS'] = 3
    data_fc["PROTO"] = "FCQUIC"

    data_fc_cca_uc = read_csv_single("res-01-19-loss-uc-path.csv", filter_columns=[])
    data_fc_cca_uc["PROTO"] = r"FCQUIC-CCA$_{uc}$"
    data_fc_cca_uc = data_fc_cca_uc[data_fc_cca_uc["NB_IMPACTED_LOSS"] < 4]

    data_quic = read_csv_single("res-08-12-test-loss-quic-2.csv", filter_columns=[])
    data_quic["PROTO"] = "QUIC"

    data_norm = parse_norm_results("norm_result_loss", by_nb_lossy=True)
    data_norm.loc[-1] = [15, 3, 1000000000000]
    data_norm["PROTO"] = "NORM"
    for i in range(1, 4):
        print(data_norm[data_norm["NB_IMPACTED_LOSS"] == i].shape)

    df = pd.concat([data_quic, data_norm, data_fc, data_fc_cca_uc])
    df = df[df["RCT"].notnull()]
    df["RCT"] /= 1000
    df["EBW"] = 1000 * 8 / df["RCT"]
    df["NB_IMPACTED_LOSS"] *= 4

    latexify(fig_height=FIG_HEIGHT * 0.8, nb_subplots_line=2, columns=1)
    fig, ax = plt.subplots()

    put_shade(ax, xs = [0.5 + i for i in range(4)])

    palette = sns.color_palette("colorblind")
    palette = [palette[0], palette[4], palette[2], palette[5]]
    a = sns.violinplot(df, x="NB_IMPACTED_LOSS", y="EBW", hue="PROTO", ax=ax, cut=0, fill=False, density_norm="width", palette=palette)
    h, l = a.get_legend_handles_labels()
    l[1] = r"NORM$_{sync}$"
    a.legend_.remove()
    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=l, bbox_to_anchor=(0.91, 1.1))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    ax.set_yticks([0, 50, 100, 200, 300])

    ax.set_xlabel("Number of lossy receivers")
    ax.set_ylabel("Goodput [Mbps]")
    # nticks = 9
    # maj_loc = ticker.LogLocator(numticks=nticks)
    # min_loc = ticker.LogLocator(subs='all', numticks=nticks)
    # ax.yaxis.set_major_locator(maj_loc)
    # ax.yaxis.set_minor_locator(min_loc)
    ax.yaxis.set_major_formatter(ScalarIntegerFormatterForceFormat())
    ax.grid(True, which="both")
    ax.set_axisbelow(True)
    plt.savefig("fr_ebw_loss.pdf", bbox_inches="tight")


if __name__ == "__main__":
    plot_rct_cdf()
    # plot_throughput()
    # plot_ebw_by_poisson()
    # plot_nb_ctl()
    # plot_smoothed_rtt_nb_ctl()
    # plot_by_loss()
    # plot_throughput_line()
    # plot_by_block()
    # plot_violin_description()
    # plot_loss_related()