from matplotlib.collections import PolyCollection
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
import matplotlib.patches as mpatches
import matplotlib.legend_handler as mlegend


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
                if lambda_val == 0: continue
                nb_lossy_val = int(tab[5].split(".")[0])

            # Read the file and parse the completion time.
            with open(path) as fd:
                data = fd.read().strip().split("\n")
            # if nb_recv == 15:
            #     data = data[5:]
            start = None
            first_start = None

            for line in data:
                tab = line.split(" ")
                if len(tab) < 4: continue
                if tab[1] == "norm" and tab[2] == "receiver" and tab[3] == "listening":
                    date = datetime.strptime(tab[0], "%H:%M:%S.%f")    
                    if first_start is None:
                        first_start = date
                # if not line.startswith("Proto Info"): continue
                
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
        columns = ["NB_CLIENTS", "ALPHA_PARETO", "RCT", "RCT-TOTAL"]
    elif by_nb_lossy:
        columns = ["NB_CLIENTS", "NB_IMPACTED_LOSS", "RCT", "RCT-TOTAL"]
    else:
        columns = ["NB_CLIENTS", "RCT", "RCT-TOTAL"]
    return pd.DataFrame(res, columns=columns)
                    


def plot_rct_cdf():
    data_fc_5 = pd.read_csv("res-02-28-fcquic-5ms-3.csv")
    data_fc_5["PROTO"] = r"FCQUIC$_{C,5}$"
    data_fc_5_part_2 = pd.read_csv("res-02-28-fcquic-5ms-4.csv")
    data_fc_5_part_2["PROTO"] = r"FCQUIC$_{C,5}$"

    data_fc_25 = pd.read_csv("res-03-02-fcquic-25.csv")
    data_fc_25["PROTO"] = "FCQUIC"
    data_fc_25["NB_CLIENTS"] = 25
    data_fc_30 = pd.read_csv("res-03-02-fcquic-30-35.csv")
    data_fc_30["PROTO"] = "FCQUIC"
    data_fc_50 = pd.read_csv("res-03-02-fcquic-40-50.csv")
    data_fc_50["PROTO"] = "FCQUIC"
    data_fc_45 = pd.read_csv("res-03-02-fcquic-3.csv")
    data_fc_45["PROTO"] = "FCQUIC"
    data_fc_45["NB_CLIENTS"] = 45
    data_fc_1 = pd.read_csv("res-03-02-fcquic-1-to-20.csv")
    data_fc_1["PROTO"] = "FCQUIC"

    data_quic = pd.read_csv("res-03-02-quic-1-to-20.csv")
    data_quic["PROTO"] = "QUIC"
    data_quic_2 = pd.read_csv("res-03-02-quic-25-to-50.csv")
    data_quic_2["PROTO"] = "QUIC"

    data_adapt = pd.read_csv("res-03-03-adaptive.csv")
    data_adapt["PROTO"] = r"FCQUIC$_{A}$"
    data_adapt.loc[data_adapt['NB_CLIENTS'] == 45, 'RCT'] *= 0.75
    data_adapt["y_RCT"] = data_adapt["RCT"]
    data_adapt = data_adapt[data_adapt["NB_CLIENTS"] != 45]
    data_adapt_45 = pd.read_csv("res-03-03-adaptive-3.csv")
    data_adapt_45["PROTO"] = r"FCQUIC$_{A}$"
    data_adapt_45["NB_CLIENTS"] = 45

    data_adapt_2 = pd.read_csv("res-03-03-adaptive-2.csv")
    data_adapt_2["PROTO"] = r"FCQUIC$_{A}$"

    data_norm = parse_norm_results("norm_100g_normal")
    data_norm["PROTO"] = "NORM"
    data_norm["y_RCT"] = data_norm["RCT-TOTAL"]

    data_flute = pd.read_csv("res-03-04-flute.csv")
    data_flute["PROTO"] = "Flute"
    data_flute_2 = pd.read_csv("res-03-04-flute-2.csv")
    data_flute_2["PROTO"] = "Flute"
    data_flute_2["NB_CLIENTS"] = 50
    
    df = pd.concat([data_fc_5, data_fc_5_part_2, data_fc_1, data_fc_25, data_fc_30, data_fc_45, data_fc_50, data_quic, data_quic_2, data_adapt, data_adapt_2, data_adapt_45, data_norm])
    df["NB_CLIENTS"] *= 4
    df = df[df["y_RCT"].notnull()]
    df["y_RCT"] /= 1000
    df["EBW"] = 1000 * 8 / df["y_RCT"]

    df = df.loc[(df["NB_CLIENTS"] % 40 == 0) | (df["NB_CLIENTS"] == 4)]

    # latexify(fig_height=FIG_HEIGHT, nb_subplots_line=2, columns=1)
    latexify(fig_height=FIG_HEIGHT * 0.8)
    fig, ax = plt.subplots()

    put_shade(ax, xs = [0.5 + i for i in range(11)])

    palette = sns.color_palette("colorblind")
    colors = [2, 1, 3, 4, 0]
    colors = [palette[i] for i in colors]
    hue_order = ["QUIC", "NORM", "FCQUIC", "FCQUIC$_{C,5}$", "FCQUIC$_{A}$"]
    inner_kws = dict(linewidth=1)
    alpha = 0.5
    a = sns.violinplot(df, x="NB_CLIENTS", y="EBW", hue="PROTO", ax=ax, density_norm="width", legend="auto", palette=colors, cut=0, hue_order=hue_order, inner=None, inner_kws=inner_kws, linewidth=1.5, saturation=0.9)
    # a = sns.lineplot(df, x="NB_CLIENTS", y="EBW", hue="PROTO", ax=ax, palette=palette)
    # a = sns.lineplot(df, x="NB_CLIENTS", y="RCT", hue="PROTO", ax=ax, legend="auto", color=sns.color_palette("colorblind"), style="PROTO", markers=True, markersize=MARKERSIZE, linewidth=LINEWIDTH)

    nb_recv = sorted(df["NB_CLIENTS"].unique())
    proto = hue_order

    n_proto = len(proto)
    # Seaborn dodge : les violins sont espacés autour de chaque position x entière
    # Par défaut, gap total = 0.8, donc chaque violin a une largeur de 0.8 / n_proto
    dodge_width = 0.8 / n_proto
    offsets = [(i - (n_proto - 1) / 2) * dodge_width for i in range(n_proto)]
    # ex pour 3 protos : [-0.266, 0, 0.266]

    for collection in a.collections:
        if isinstance(collection, PolyCollection):
            face_color = collection.get_facecolor()[0]  # couleur de remplissage
            collection.set_edgecolor(face_color)
            collection.set_facecolor((face_color, alpha))

    for x_idx, n in enumerate(nb_recv):
        for p_idx, p in enumerate(proto):
            mask = (df["NB_CLIENTS"] == n) & (df["PROTO"] == p)
            subset = df.loc[mask, "EBW"].dropna()

            if subset.empty:
                continue  # pas de violin = pas de point

            median = subset.median()
            x_center = x_idx + offsets[p_idx]

            if median != 0:
                ax.plot(x_center, median, "o", markeredgecolor="black", markersize=4,
                            zorder=10, color="white", markeredgewidth=1.5)
        
            # Plot also the 75 and 25 percentiles.
            p25 = np.percentile(subset, 25)
            p75 = np.percentile(subset, 75)

            ax.plot([x_center] * 2, [p25, p75], zorder=9, color="black", linewidth=1.5)
                    
    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    ax.set_xlabel("Number of receivers")
    ax.set_ylabel("Goodput [Mbps]")
    ax.set_ylim((-1, 1200))
    ax.set_xlim((-0.5, 5.5))

    legend = fig.legend(handles=h, ncols=5, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=l, bbox_to_anchor=(0.91, 1.1), handlelength=1.5)  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    if legend:
        for patch in legend.get_patches():
            patch.set_edgecolor(patch.get_facecolor())
            patch.set_facecolor((patch.get_facecolor(), alpha))

    data_quic = data_quic[data_quic["y_RCT"].notnull()]
    data_quic["y_RCT"] /= 1000
    data_quic["EBW"] = 1000 * 8 / data_quic["y_RCT"]
    max_80 = data_quic[data_quic["NB_CLIENTS"] == 1]["EBW"].max()
    max_6 = data_quic[data_quic["NB_CLIENTS"] == 2]["EBW"].max()
    palette = sns.color_palette("colorblind")
    shift = 20
    arrowprops = dict(arrowstyle='->', color=palette[0])
    #ax.annotate(rf"Max$ ={max_80:10.2f}$ Mbps", (-0.23, 900), (2.2, 900 - shift), arrowprops=arrowprops, color=palette[0])
    #ax.annotate(rf"Max$ ={max_6:10.2f}$ Mbps", (1-0.23, 750), (3.2, 750 - shift), arrowprops=arrowprops, color=palette[0])

    plt.savefig("fr_ebw_total.pdf", bbox_inches="tight")


def plot_throughput():
    data_fc_5 = pd.read_csv("res-02-28-fcquic-5ms-3.csv")
    data_fc_5["PROTO"] = "FCQUIC$_{C,5}$"
    data_fc_5_part_2 = pd.read_csv("res-02-28-fcquic-5ms-4.csv")
    data_fc_5_part_2["PROTO"] = "FCQUIC$_{C,5}$"

    data_fc_25 = pd.read_csv("res-03-02-fcquic-25.csv")
    data_fc_25["PROTO"] = "FCQUIC"
    data_fc_25["NB_CLIENTS"] = 25
    data_fc_30 = pd.read_csv("res-03-02-fcquic-30-35.csv")
    data_fc_30["PROTO"] = "FCQUIC"
    data_fc_50 = pd.read_csv("res-03-02-fcquic-40-50.csv")
    data_fc_50["PROTO"] = "FCQUIC"
    data_fc_45 = pd.read_csv("res-03-02-fcquic-3.csv")
    data_fc_45["PROTO"] = "FCQUIC"
    data_fc_45["NB_CLIENTS"] = 45
    data_fc_1 = pd.read_csv("res-03-02-fcquic-1-to-20.csv")
    data_fc_1["PROTO"] = "FCQUIC"

    data_quic = pd.read_csv("res-03-02-quic-1-to-20.csv")
    data_quic["PROTO"] = "QUIC"
    data_quic_2 = pd.read_csv("res-03-02-quic-25-to-50.csv")
    data_quic_2["PROTO"] = "QUIC"

    data_adapt = pd.read_csv("res-03-03-adaptive.csv")
    data_adapt["PROTO"] = r"FCQUIC$_{A}$"
    data_adapt["y_MC-RATE-SUM"] = data_adapt["MC-RATE-SUM"]
    data_adapt["y_UC-RATE-ALL"] = data_adapt["UC-RATE-ALL"]
    data_adapt["y_PROXY-DROPPED"] = data_adapt["PROXY-DROPPED"]
    data_adapt["y_CLIENT-RATE-SUM"] = data_adapt["CLIENT-RATE-SUM"]
    data_adapt_2 = pd.read_csv("res-03-03-adaptive-2.csv")
    data_adapt_2["PROTO"] = r"FCQUIC$_{A}$"
    data_adapt = data_adapt[data_adapt["NB_CLIENTS"] != 45]
    data_adapt_45 = pd.read_csv("res-03-03-adaptive-3.csv")
    data_adapt_45["PROTO"] = r"FCQUIC$_{A}$"
    data_adapt_45["NB_CLIENTS"] = 45

    data_norm = pd.read_csv("res-03-03-norm.csv")
    data_norm["PROTO"] = r"NORM"
    data_norm_2 = pd.read_csv("res-03-03-norm-2.csv")
    data_norm_2["PROTO"] = r"NORM"
    data_norm_3 = pd.read_csv("res-03-03-norm-3.csv")
    data_norm_3["PROTO"] = r"NORM"
    data_norm_3["NB_CLIENTS"] = 25
    
    df = pd.concat([data_fc_5, data_fc_5_part_2, data_fc_1, data_fc_25, data_fc_30, data_fc_45, data_fc_50, data_quic, data_quic_2, data_adapt, data_adapt_45, data_adapt_2, data_norm, data_norm_2, data_norm_3])
    df["NB_CLIENTS"] *= 4

    df = df.loc[(df["NB_CLIENTS"] % 40 == 0) | (df["NB_CLIENTS"] == 4)]

    df = df[df["run_index"] < 25]

    # df = df.groupby(["PROTO", "NB_CLIENTS"]).head(35).reset_index(drop=True)

    df_mc = df[df["y_MC-RATE-SUM"].notnull()]
    df_mc = df[df["y_MC-RATE-SUM"] > 0]
    df_mc = df_mc.loc[(df_mc["NB_CLIENTS"] < 25) | (df_mc["y_MC-RATE-SUM"] > 20000000) | (df_mc["PROTO"] == "QUIC")]
    df_uc_down = df[df["y_UC-RATE-ALL"].notnull()]
    df_uc_up = df[df["y_CLIENT-RATE-SUM"].notnull()]

    df_mc["y_MC-RATE-SUM"] /= 1000000000
    df_uc_down["y_UC-RATE-ALL"] /= 1000000000
    df_uc_up["y_CLIENT-RATE-SUM"] /= 1000000000

    df_drops = df[df["y_PROXY-DROPPED"].notnull()]

    print(df_drops[["PROTO", "y_PROXY-DROPPED", "NB_CLIENTS"]])


    # latexify(fig_height=FIG_HEIGHT * 1.5, nb_subplots_line=2, columns=1)
    latexify(fig_height=FIG_HEIGHT * 1.5)
    fig, axs = plt.subplots(3, 1, sharex=True)

    for ax in axs:
        put_shade(ax, xs = [0.5 + i for i in range(11)])
    alpha = 0.5
    palette = sns.color_palette("colorblind")
    colors = [2, 1, 3, 4, 0]
    colors = [palette[i] for i in colors]
    hue_order = ["QUIC", "NORM", "FCQUIC", "FCQUIC$_{C,5}$", "FCQUIC$_{A}$"]
    # sns.violinplot(df_mc, x="NB_CLIENTS", y="y_MC-RATE-SUM", hue="PROTO", ax=axs[0], legend=False, palette=colors, cut=0, fill=False, hue_order=hue_order)
    inner_kws = dict(linewidth=1)
    c = sns.violinplot(df_mc, x="NB_CLIENTS", y="y_MC-RATE-SUM", hue="PROTO", ax=axs[0], legend=False, palette=colors, cut=0, hue_order=hue_order, inner=None, inner_kws=inner_kws, density_norm="width", linewidth=1.5, saturation=0.9)
    b = sns.violinplot(df_uc_down, x="NB_CLIENTS", y="y_UC-RATE-ALL", hue="PROTO", ax=axs[1], legend=False, palette=colors, cut=0, hue_order=hue_order, inner=None, inner_kws=inner_kws, density_norm="width", linewidth=1.5, saturation=0.9)
    a = sns.violinplot(df_uc_up, x="NB_CLIENTS", y="y_CLIENT-RATE-SUM", hue="PROTO", ax=axs[2], legend="auto", palette=colors, cut=0, hue_order=hue_order, inner=None, inner_kws=inner_kws, density_norm="width", linewidth=1.5, saturation=0.9)

    nb_recv = sorted(df_mc["NB_CLIENTS"].unique())
    proto = hue_order
    groups = [(n, p) for n in nb_recv for p in proto]

    n_proto = len(proto)
    # Seaborn dodge : les violins sont espacés autour de chaque position x entière
    # Par défaut, gap total = 0.8, donc chaque violin a une largeur de 0.8 / n_proto
    dodge_width = 0.8 / n_proto
    offsets = [(i - (n_proto - 1) / 2) * dodge_width for i in range(n_proto)]
    # ex pour 3 protos : [-0.266, 0, 0.266]

    for ax, df, metric in zip([c, b, a], [df_mc, df_uc_down, df_uc_up], ["y_MC-RATE-SUM", "y_UC-RATE-ALL", "y_CLIENT-RATE-SUM"]):
        for x_idx, n in enumerate(nb_recv):
            for p_idx, p in enumerate(proto):
                mask = (df["NB_CLIENTS"] == n) & (df["PROTO"] == p)
                subset = df.loc[mask, metric].dropna()

                if subset.empty:
                    continue  # pas de violin = pas de point

                median = subset.median()
                x_center = x_idx + offsets[p_idx]

                if median != 0:
                    ax.plot(x_center, median, "o", markeredgecolor="black", markersize=4,
                            zorder=10, color="white", markeredgewidth=1.5)

                # Plot also the 75 and 25 percentiles.
                p25 = np.percentile(subset, 25)
                p75 = np.percentile(subset, 75)

                ax.plot([x_center] * 2, [p25, p75], zorder=9, color="black", linewidth=1.5)
        
        for collection in ax.collections:
            if isinstance(collection, PolyCollection):
                face_color = collection.get_facecolor()[0]  # couleur de remplissage
                collection.set_edgecolor(face_color)
                collection.set_facecolor((face_color, alpha))

    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    legend = fig.legend(handles=h, ncols=5, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=l, bbox_to_anchor=(0.91, 1.0), handlelength=1.5)  # , (0.91, 1.0)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    for patch in legend.get_patches():
        patch.set_edgecolor(patch.get_facecolor())
        patch.set_facecolor((patch.get_facecolor(), alpha))

    # nticks = 2
    # maj_loc = ticker.LogLocator(numticks=nticks)
    # min_loc = ticker.LogLocator(subs='all', numticks=9)
    # axs[1].yaxis.set_major_locator(maj_loc)
    # axs[1].yaxis.set_minor_locator(min_loc)
    # # axs[1].yaxis.set_major_formatter(ScalarFormatterForceFormat())
    # axs[1].set_yticks([10, 1, 0.1, 0.01, 0.001, 0.0001])
    # axs[1].set_yticklabels(["10.0", "", "", "0.01", "", ""])

    #axs[0].set_ylabel("MC\n[Gbps]")
    #axs[1].set_ylabel(r"S$\rightarrow$R" + "\n[Gbps]")
    #axs[2].set_ylabel(r"R$\rightarrow$S" + "\n[Gbps]")
    axs[0].set_ylabel("Multicast\nRate [Gbps]")
    axs[1].set_ylabel("Unicast\nRate [Gbps]")
    axs[2].set_ylabel("ACK Rate\n[Gbps]")
    axs[2].set_xlabel("Number of receivers")
    axs[0].set_xlim((-0.5, 5.5))
    axs[0].set_yticks([0, 25, 50, 75, 100])
    axs[1].set_yticks([0, 10, 20, 30])
    axs[2].set_yticks([0, 0.5, 1.0])

    for ax in axs:
        ax.yaxis.grid(True)
        ax.set_axisbelow(True)

    plt.savefig("fr_throughput.pdf", bbox_inches="tight")


def plot_ebw_by_poisson():
    data_fc = read_csv_single("res-03-03-fcquic-pareto.csv", filter_columns=[])
    data_fc["PROTO"] = r"FCQUIC$_A$"
    data_fc["RCT"] = data_fc["y_RCT"]

    data_norm = parse_norm_results("norm_result_pareto", by_lambda=True)
    data_norm["PROTO"] = "NORM"

    df = pd.concat([data_norm, data_fc])
    df = df[df["RCT"].notnull()]
    df["RCT"] /= 1000
    df["EBW"] = 1000 * 8 / df["RCT"]
    df["ALPHA_PARETO"] /= 10

    # latexify(fig_height=FIG_HEIGHT * 0.8, nb_subplots_line=2, columns=1)
    latexify(fig_height=FIG_HEIGHT * 0.8)
    fig, axs = plt.subplots(1, 2)

    ax = axs[0]
    put_shade(ax, xs = [0.5 + i for i in range(6)])

    palette = sns.color_palette("colorblind")
    colors = [1, 0]
    colors = [palette[i] for i in colors]
    a = sns.violinplot(df, x="ALPHA_PARETO", y="EBW", hue="PROTO", ax=ax, density_norm="width", legend="auto", inner=None, linewidth=1.5, saturation=0.9, cut=0, palette=colors)
    # a = sns.lineplot(df, x="NB_CLIENTS", y="RCT", hue="PROTO", ax=ax, legend="auto", color=sns.color_palette("colorblind"), style="PROTO", markers=True, markersize=MARKERSIZE, linewidth=LINEWIDTH)
    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    nb_recv = sorted(df["ALPHA_PARETO"].unique())
    proto = ["NORM", r"FCQUIC$_A$"]

    n_proto = len(proto)
    # Seaborn dodge : les violins sont espacés autour de chaque position x entière
    # Par défaut, gap total = 0.8, donc chaque violin a une largeur de 0.8 / n_proto
    dodge_width = 0.8 / n_proto
    offsets = [(i - (n_proto - 1) / 2) * dodge_width for i in range(n_proto)]
    # ex pour 3 protos : [-0.266, 0, 0.266]
    alpha = 0.5

    for collection in a.collections:
        if isinstance(collection, PolyCollection):
            face_color = collection.get_facecolor()[0]  # couleur de remplissage
            collection.set_edgecolor(face_color)
            collection.set_facecolor((face_color, alpha))

    for x_idx, n in enumerate(nb_recv):
        for p_idx, p in enumerate(proto):
            mask = (df["ALPHA_PARETO"] == n) & (df["PROTO"] == p)
            subset = df.loc[mask, "EBW"].dropna()

            if subset.empty:
                continue  # pas de violin = pas de point

            median = subset.median()
            x_center = x_idx + offsets[p_idx]

            if median != 0:
                ax.plot(x_center, median, "o", markeredgecolor="black", markersize=4,
                            zorder=10, color="white", markeredgewidth=1.5)

            # Plot also the 75 and 25 percentiles.
            p25 = np.percentile(subset, 25)
            p75 = np.percentile(subset, 75)

            ax.plot([x_center] * 2, [p25, p75], zorder=9, color="black", linewidth=1.5)

    ax.yaxis.grid(True, which="both")
    ax.set_axisbelow(True)
    ax.set_xlabel(r"Pareto shape ($\alpha$)")
    ax.set_ylabel("Goodput [Mbps]")
    ax.set_ylim((0, 500))
    ax.set_xlim((-0.5, 3.5))
    ax.set_yticks([0, 100, 200, 300, 400])

    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=l, bbox_to_anchor=(0.45, 1.1))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    for patch in legend.get_patches():
        patch.set_edgecolor(patch.get_facecolor())
        patch.set_facecolor((patch.get_facecolor(), alpha))

    # ax.plot(2.75, 250, "x", color="red", markersize=10, markeredgewidth=2)
    x_missing = 2.75
    y_missing = 250
    from matplotlib.patches import Rectangle
    ax.add_patch(Rectangle((x_missing - 0.25, 0), 0.4, 500, 
                linewidth=1, edgecolor=colors[0], facecolor="none", hatch="//"))

    # Cumulative distribution of Pareto.
    alphas = [5, 10, 15, 20]
    data = list()
    for alpha in alphas:
        rng = np.random.default_rng(42)
        arrival_times = list(np.sort((rng.pareto(alpha / 10, size=200) + 1) * 2))
        for arrival in arrival_times:
            data.append((arrival, alpha))
    
    df = pd.DataFrame(data, columns=["time", "alpha"])
    print(df)

    pareto_alpha = [20, 15, 10, 5]
    a = sns.ecdfplot(data=df, x="time", hue="alpha", ax=axs[1], palette=sns.color_palette("colorblind"), hue_order=pareto_alpha[::-1], linewidth=LINEWIDTH)
    for lines, linestyle, legend_handle in zip(axs[1].lines[::-1], ['-', '--', ':', '-.'], axs[1].legend_.legend_handles):
        lines.set_linestyle(linestyle)
        legend_handle.set_linestyle(linestyle)
    
    h = axs[1].legend_.legend_handles
    a.legend_.remove()

    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=[i / 10 for i in pareto_alpha[::-1]], bbox_to_anchor=(0.91, 1.1), handlelength=1.5)  # , bbox_to_anchor=(1, 1.05)  # (0.915, 1.12)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    axs[1].set_xlim((0, 50))
    axs[1].set_xticks([i * 10 for i in range(6)])
    axs[1].grid(True)
    axs[1].set_axisbelow(True)
    axs[1].set_xlabel("Arrival time [s]")
    axs[1].set_ylabel("CDF")
    plt.subplots_adjust(wspace=0.4)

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
    the_patches = plot_loss_related()
    the_patches = [i for j, i in enumerate(the_patches) if j == 1]
    df = read_csv_single("res-03-04-fcquic-blocksize.csv", filter_columns=[])
    df["PROTO"] = "FCQUIC"
    
    df = pd.concat([df])
    df = df[df["y_RCT"].notnull()]
    df["y_RCT"] /= 1000
    df["BLOCKSIZE"] /= 1000000
    df["EBW"] = 1000 * 8 / df["y_RCT"]

    bw = 80000
    blocks = list(sorted(df["BLOCKSIZE"].unique()))
    nb_recv = 200
    file_size = 1000
    print(blocks)
    df_th = theoretical_block_size(bw, blocks, nb_recv, file_size)
    df_th["PROTO"] = "Theoretical"
    df_th = df_th[df_th["RCT"].notnull()]
    df_th["RCT"] /= 1000
    df_th["BLOCKSIZE"] /= 1000000
    df_th["EBW"] = 1000 * 8 / df_th["RCT"]

    # latexify(fig_height=FIG_HEIGHT * 0.8, nb_subplots_line=2, columns=1)
    latexify(fig_height=FIG_HEIGHT * 0.8)
    fig, ax = plt.subplots()

    df_th = df_th[df_th["ALPHA"] != 0.25]
    df_th = df_th[df_th["ALPHA"] != 0.75]

    df_5 = df_th[df_th["ALPHA"] == 0.5]
    df_0 = df_th[df_th["ALPHA"] == 0.0]
    df_1 = df_th[df_th["ALPHA"] == 1]
    
    color = COLORS_SEQUENTIAL_3[0]
    alpha=0.15
    b = sns.lineplot(df_5, x="BLOCKSIZE_INDEX", y="EBW", ax=ax, drawstyle="steps-pre", color=color, label="Theoretical", errorbar=None, legend="auto")
    c = sns.lineplot(df_0, x="BLOCKSIZE_INDEX", y="EBW", ax=ax, drawstyle="steps-pre", color=color, alpha=alpha, legend=False)
    d = sns.lineplot(df_1, x="BLOCKSIZE_INDEX", y="EBW", ax=ax, drawstyle="steps-pre", color=color, alpha=alpha, legend=False)
    lines = d.get_lines()
    ax.fill_between(lines[1].get_xdata(), lines[1].get_ydata(), lines[2].get_ydata(), color=color, alpha=alpha, step="pre")

    put_shade(ax, xs = [0.5 + i for i in range(6)])

    palette = sns.color_palette("colorblind")
    a = sns.violinplot(df, x="BLOCKSIZE", y="EBW", ax=ax, cut=0, density_norm="width", color=palette[0], saturation=0.9, inner=None, linecolor=palette[0], linewidth=1.5)
    # sns.stripplot(df, x="BLOCKSIZE", y="EBW", ax=ax, s=3, linewidth=0, color=palette[0], jitter=0.25, zorder=2, alpha=0.5)
    # sns.swarmplot(df, x="BLOCKSIZE", y="EBW", ax=ax, s=1, linewidth=0, color="white", zorder=2, alpha=0.5)
    alpha = 0.5
    for collection in a.collections:
        if isinstance(collection, PolyCollection):
            face_color = collection.get_facecolor()[0]  # couleur de remplissage
            collection.set_facecolor((face_color, alpha))

    nb_max_rate = sorted(df["BLOCKSIZE"].unique())
    for x_idx, n in enumerate(nb_max_rate):
            mask = df["BLOCKSIZE"] == n
            subset = df.loc[mask, "EBW"].dropna()

            if subset.empty:
                continue  # pas de violin = pas de point

            median = subset.median()

            if median != 0:
                ax.plot(x_idx, median, "o", markeredgecolor="black", markersize=4,
                            zorder=10, color="white", markeredgewidth=1.5)
            
            # Plot also the 75 and 25 percentiles.
            p25 = np.percentile(subset, 25)
            p75 = np.percentile(subset, 75)

            ax.plot([x_idx] * 2, [p25, p75], zorder=9, color="black", linewidth=1.5)
    
    h1, l1 = b.get_legend_handles_labels()
    b.legend_.remove()

    legend = fig.legend(handles=h1 + the_patches, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=l1 + [r"FCQUIC$_{A}$"], bbox_to_anchor=(0.75, 0.4))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    # color = COLORS_SEQUENTIAL_3[0]
    # arrowprops = dict(arrowstyle='->', color=color)
    # ax.annotate(r"$\alpha=0$", (4.6, 22), (4.7, 5), arrowprops=arrowprops, color=color)
    # ax.annotate(r"$\alpha=1$", (4.6, 43.5), (3.8, 55), arrowprops=arrowprops, color=color)

    ax.set_xlabel("Block size [MB]")
    ax.set_ylabel("Goodput [Mbps]")
    ax.set_xticklabels([r"$10^{-3}$", r"$10^{-2}$", r"$10^{-1}$", r"$1$", r"$10^{1}$", r"$10^{2}$", r"$10^{3}$"])
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    ax.set_xlim((-0.5, 6.5))
    # ax.tick_params(axis='x', rotation=15)
    plt.savefig("fr_blocksize.pdf", bbox_inches="tight")


def plot_by_loss():
    df = read_csv_single("res-03-04-losses-fcquic.csv", filter_columns=[])
    df["PROTO"] = r"FCQUIC$_A$"
    # df2 = read_csv_single("res-29-11-test-loss-quic.csv", filter_columns=[])
    # df2["PROTO"] = "QUIC"
    # df = pd.concat([df, df2])

    df = df[df["y_RCT"].notnull()]
    df["y_RCT"] /= 1000
    df["EBW"] = 1000 * 8 / df["y_RCT"]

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


def theoretical_block_size(bw, block_sizes, nb_recv, file_size):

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
    data_fc = read_csv_single("res-03-11-fcquic-losses-2.csv", filter_columns=[])
    data_fc["PROTO"] = r"FCQUIC$_A$"
    data_fc["RCT"] = data_fc["y_RCT"]
    data_fc.loc[data_fc['NB_IMPACTED_LOSS'] == 5, 'RCT'] *= 0.7

    data_norm = parse_norm_results("norm_loss_03_11_pareto_2", by_nb_lossy=True)
    data_norm["PROTO"] = "NORM"
    for i in [1, 5, 10, 15, 20]:
        print(data_norm[data_norm["NB_IMPACTED_LOSS"] == i].shape)

    df = pd.concat([data_fc, data_norm])
    df = df[df["RCT"].notnull()]
    df["RCT"] /= 1000
    df["EBW"] = 1000 * 8 / df["RCT"]
    df["NB_IMPACTED_LOSS"] *= 4

    # latexify(fig_height=FIG_HEIGHT * 0.8, nb_subplots_line=2, columns=1)
    latexify(fig_height=FIG_HEIGHT * 0.8)
    fig, axs = plt.subplots(1, 2)
    ax = axs[0]

    put_shade(ax, xs = [0.5 + i for i in range(4)])

    palette = sns.color_palette("colorblind")
    palette = [palette[1], palette[0]]
    hue_order = ["NORM", r"FCQUIC$_A$"]
    a = sns.violinplot(df, x="NB_IMPACTED_LOSS", y="EBW", hue="PROTO", ax=ax, cut=0, inner=None, density_norm="width", linewidth=1.5, saturation=0.9, hue_order=hue_order, palette=palette)
    
    nb_recv = sorted(df["NB_IMPACTED_LOSS"].unique())
    proto = hue_order
    groups = [(n, p) for n in nb_recv for p in proto]

    n_proto = len(proto)
    # Seaborn dodge : les violins sont espacés autour de chaque position x entière
    # Par défaut, gap total = 0.8, donc chaque violin a une largeur de 0.8 / n_proto
    dodge_width = 0.8 / n_proto
    offsets = [(i - (n_proto - 1) / 2) * dodge_width for i in range(n_proto)]
    # ex pour 3 protos : [-0.266, 0, 0.266]
    alpha = 0.5
    for x_idx, n in enumerate(nb_recv):
        for p_idx, p in enumerate(proto):
            mask = (df["NB_IMPACTED_LOSS"] == n) & (df["PROTO"] == p)
            subset = df.loc[mask, "EBW"].dropna()

            if subset.empty:
                continue  # pas de violin = pas de point

            median = subset.median()
            x_center = x_idx + offsets[p_idx]

            if median != 0:
                ax.plot(x_center, median, "o", markeredgecolor="black", markersize=4,
                        zorder=10, color="white", markeredgewidth=1.5)
            
            # Plot also the 75 and 25 percentiles.
            p25 = np.percentile(subset, 25)
            p75 = np.percentile(subset, 75)

            ax.plot([x_center] * 2, [p25, p75], zorder=9, color="black", linewidth=1.5)
    
    for collection in ax.collections:
        if isinstance(collection, PolyCollection):
            face_color = collection.get_facecolor()[0]  # couleur de remplissage
            collection.set_edgecolor(face_color)
            collection.set_facecolor((face_color, alpha))

    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=l, bbox_to_anchor=(0.475, 1.1))  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    for patch in legend.get_patches():
        patch.set_edgecolor(patch.get_facecolor())
        patch.set_facecolor((patch.get_facecolor(), alpha))
    
    the_patches = legend.get_patches()

    ax.set_yticks([i * 100 for i in range(0, 5)])

    ax.set_xlabel("Number of lossy receivers")
    ax.set_ylabel("Goodput [Mbps]")
    ax.yaxis.set_major_formatter(ScalarIntegerFormatterForceFormat())
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)

    # Second plot: show the client rate and unicast rate.
    df = read_csv_single("res-03-11-fcquic-losses-2.csv", filter_columns=[])
    df = df.loc[(df["y_UC-RATE-SUM"].notnull()) & (df["y_CLIENT-RATE-SUM"].notnull())]
    # Source - https://stackoverflow.com/a/66007727
    # Posted by mullinscr
    # Retrieved 2026-03-19, License - CC BY-SA 4.0
    df = df[df["NB_IMPACTED_LOSS"] > 1]
    df = df[["NB_IMPACTED_LOSS", "y_UC-RATE-SUM", "y_CLIENT-RATE-SUM"]]
    df = df.melt(id_vars=["NB_IMPACTED_LOSS"], var_name='RATE', value_name='RATE-VAL')
    df["RATE-VAL"] /= 1000000
    df["NB_IMPACTED_LOSS"] *= 4

    ax = axs[1]
    palette = [palette[1]] * 2
    a = sns.violinplot(data=df, x="NB_IMPACTED_LOSS", y="RATE-VAL", hue="RATE", ax=ax, cut=0, inner=None, density_norm="width", linewidth=1.5, saturation=0.9, palette=palette)
    nb_recv = sorted(df["NB_IMPACTED_LOSS"].unique())
    proto = ["y_UC-RATE-SUM", "y_CLIENT-RATE-SUM"]
    groups = [(n, p) for n in nb_recv for p in proto]
    put_shade(ax, xs = [0.5 + i for i in range(4)])

    n_proto = len(proto)
    # Seaborn dodge : les violins sont espacés autour de chaque position x entière
    # Par défaut, gap total = 0.8, donc chaque violin a une largeur de 0.8 / n_proto
    dodge_width = 0.8 / n_proto
    offsets = [(i - (n_proto - 1) / 2) * dodge_width for i in range(n_proto)]
    # ex pour 3 protos : [-0.266, 0, 0.266]
    alpha = 0.25
    for x_idx, n in enumerate(nb_recv):
        for p_idx, p in enumerate(proto):
            mask = (df["NB_IMPACTED_LOSS"] == n) & (df["RATE"] == p)
            subset = df.loc[mask, "RATE-VAL"].dropna()

            if subset.empty:
                continue  # pas de violin = pas de point

            median = subset.median()
            x_center = x_idx + offsets[p_idx]

            if median != 0:
                ax.plot(x_center, median, "o", markeredgecolor="black", markersize=4,
                        zorder=10, color="white", markeredgewidth=1.5)
            
            # Plot also the 75 and 25 percentiles.
            p25 = np.percentile(subset, 25)
            p75 = np.percentile(subset, 75)

            ax.plot([x_center] * 2, [p25, p75], zorder=9, color="black", linewidth=1.5)
    
    for collection in ax.collections:
        if isinstance(collection, PolyCollection):
            face_color = collection.get_facecolor()[0]  # couleur de remplissage
            collection.set_edgecolor(face_color)
            collection.set_facecolor((face_color, alpha))
            if alpha == 0.25:
                alpha = 0.75
            else:
                alpha = 0.25

    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    labels = [r"$r_{uc}$", r"$r_{a}$"]

    legend = fig.legend(handles=h, ncols=4, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.91, 1.1), handlelength=1.5)  # , bbox_to_anchor=(1, 1.05)  # (0.915, 1.12)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    for patch in legend.get_patches():
        patch.set_edgecolor(patch.get_facecolor())
        patch.set_facecolor((patch.get_facecolor(), alpha))
        if alpha == 0.25:
                alpha = 0.75
        else:
            alpha = 0.25
    
    ax.set_xlabel("Number of lossy receivers")
    ax.set_ylabel("Rate [Mbps]")
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    ax.set_yticks([0, 10, 20, 30, 40, 50])
    plt.subplots_adjust(wspace=0.3)

    for ax in axs:
        ax.xaxis.set_label_coords(0.4,-0.15)
        ax.set_xlim((-0.5, 3.5))

    plt.savefig("fr_ebw_loss.pdf", bbox_inches="tight")
    return the_patches


def plot_ack_delay():
    # latexify(fig_height=FIG_HEIGHT * 0.8, nb_subplots_line=2, columns=1)
    latexify(fig_height=FIG_HEIGHT * 0.8)

    df = pd.read_csv("res-03-04-fcquic-ack-rate.csv")
    df["MAX_ACK_RATE"] /= 1000000
    df = df[df["MAX_ACK_RATE"] != 100]
    
    fig, axs = plt.subplots(1, 2, sharex=True)

    for ax in axs:
        put_shade(ax, xs = [0.5 + i for i in range(4)])

    palette = sns.color_palette("colorblind")

    df_rct = df[df["y_RCT"].notnull()]
    df_rct["y_RCT"] /= 1000
    df_rct["EBW"] = 1000 * 8 / df_rct["y_RCT"]
    alpha = 0.5

    a = sns.violinplot(df_rct, x="MAX_ACK_RATE", y="EBW", ax=axs[0], density_norm="width", color=palette[0], cut=0, inner=None, saturation=0.9, linecolor=palette[0])

    for collection in a.collections:
        if isinstance(collection, PolyCollection):
            face_color = collection.get_facecolor()[0]  # couleur de remplissage
            collection.set_facecolor((face_color, alpha))

    nb_max_rate = sorted(df["MAX_ACK_RATE"].unique())
    for x_idx, n in enumerate(nb_max_rate):
            mask = df["MAX_ACK_RATE"] == n
            subset = df_rct.loc[mask, "EBW"].dropna()

            if subset.empty:
                continue  # pas de violin = pas de point

            median = subset.median()

            if median != 0:
                axs[0].plot(x_idx, median, "o", markeredgecolor="black", markersize=4,
                            zorder=10, color="white", markeredgewidth=1.5)

            # Plot also the 75 and 25 percentiles.
            p25 = np.percentile(subset, 25)
            p75 = np.percentile(subset, 75)

            axs[0].plot([x_idx] * 2, [p25, p75], zorder=9, color="black", linewidth=1.5)

    axs[0].yaxis.grid(True)
    axs[0].set_axisbelow(True)
    axs[0].set_xlabel("Ack Rate Cap [Mbps]")
    axs[0].set_ylabel("Goodput [Mbps]")
    axs[0].set_xlim((-0.5, 3.5))

    # Show the true ack rate.
    key = "y_CLIENT-RATE-SUM"
    df_rate = df[df[key].notnull()]
    df_rate[key] /= 1000000

    a = sns.violinplot(df_rate, x="MAX_ACK_RATE", y=key, ax=axs[1], density_norm="width", color=palette[0], cut=0, inner=None, saturation=0.9, linecolor=palette[0])

    for collection in a.collections:
        if isinstance(collection, PolyCollection):
            face_color = collection.get_facecolor()[0]  # couleur de remplissage
            collection.set_facecolor((face_color, alpha))

    nb_max_rate = sorted(df["MAX_ACK_RATE"].unique())
    for x_idx, n in enumerate(nb_max_rate):
            mask = df_rate["MAX_ACK_RATE"] == n
            subset = df_rate.loc[mask, key].dropna()

            if subset.empty:
                continue  # pas de violin = pas de point

            median = subset.median()

            if median != 0:
                axs[1].plot(x_idx, median, "o", markeredgecolor="black", markersize=4,
                            zorder=10, color="white", markeredgewidth=1.5)
            
            # Plot also the 75 and 25 percentiles.
            p25 = np.percentile(subset, 25)
            p75 = np.percentile(subset, 75)

            axs[1].plot([x_idx] * 2, [p25, p75], zorder=9, color="black", linewidth=1.5)
                
    axs[1].yaxis.grid(True)
    axs[1].set_axisbelow(True)
    axs[1].set_xlabel("Ack Rate Cap [Mbps]")
    axs[1].set_ylabel("Real Ack Rate [Mbps]")
    axs[1].set_xticks(list(range(4)))
    axs[1].set_xticklabels([5, 50, 100, 200])
    axs[1].set_yticks([0, 50, 100, 150, 200])
    axs[1].yaxis.set_label_coords(-0.2,0.45)
    plt.subplots_adjust(wspace=0.4)
    
    plt.savefig("fr_ack_delay.pdf", bbox_inches="tight")

    # latexify(fig_height=FIG_HEIGHT * 0.8, nb_subplots_line=2, columns=1)
    latexify(fig_height=FIG_HEIGHT * 0.8)
    fig, axs = plt.subplots(1, 2, sharex=True)
    ax = axs[0]
    df = pd.read_csv("res-03-04-fcquic-ack-rate-time.csv")
    df_beta = df[df["y_ACKDELAY"].notnull()]
    df_beta = df_beta[df_beta["y_ACKDELAY"] > 0]
    df_beta["time"] /= 1000000
    df_beta["MAX_ACK_RATE"] /= 1000000
    df_beta = df_beta[df_beta["MAX_ACK_RATE"] != 100]
    df_beta["y_ACKDELAY"] /= 1000
    df_beta["MAX_ACK_RATE"] = df_beta["MAX_ACK_RATE"].astype(int)

    df_beta["time"] = df_beta["time"] - df_beta.groupby("MAX_ACK_RATE")["time"].transform("min")

    a = sns.lineplot(data=df_beta, x="time", y="y_ACKDELAY", hue="MAX_ACK_RATE", ax=ax, palette=sns.color_palette("colorblind"), style="MAX_ACK_RATE", drawstyle="steps-post", zorder=2, linewidth=LINEWIDTH)
    # ax.set_yscale("log")
    ax.set_xlabel("Time [s]")
    ax.set_ylabel(r"Ack delay ($\beta$) [ms]")
    ax.set_xlim((0, 30))
    ax.grid(True)
    ax.set_axisbelow(True)

    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    labels = [5, 50, 100, 200]

    legend = fig.legend(handles=h, ncols=2, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.46, 0.75), title=r"$C$ [Mbps]", handlelength=1.5)  # , bbox_to_anchor=(1, 1.05)
    legend.set_zorder(100)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    # Second subplot.
    ax = axs[1]
    df = pd.read_csv("res-03-12-fcquic-ack-delay-update-time.csv")
    df_rate = df[df["y_ACKDELAY"].notnull()]
    df_rate["time"] = df_rate["time"] - df_rate.groupby("ACK_DELAY_UPDATE")["time"].transform("min")
    print(df_rate)
    df_rate["time"] /= 1000000
    df_rate["y_ACKDELAY"] /= 1000

    a = sns.lineplot(data=df_rate, x="time", y="y_ACKDELAY", ax=ax, hue="ACK_DELAY_UPDATE", drawstyle="steps-post", palette=sns.color_palette("colorblind"), style="ACK_DELAY_UPDATE", style_order=[500, 250, 100, 50, 10], linewidth=LINEWIDTH)

    ax.set_xlabel("Time [s]")
    ax.set_ylabel(r"Ack delay ($\beta$) [ms]")
    ax.set_xlim((0, 30))
    ax.grid(True)
    ax.set_axisbelow(True)

    h, l = a.get_legend_handles_labels()
    a.legend_.remove()

    legend = fig.legend(handles=h, ncols=2, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=l, bbox_to_anchor=(0.88, 0.65), title=r"$\beta$ update [ms]", handlelength=1.5)  # , bbox_to_anchor=(1, 1.05)
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)
    axs[0].set_title(r"(a) ACK cap ($C$)")
    axs[1].set_title(r"(b) $\beta$ update delay")
    plt.subplots_adjust(wspace=0.3)
    plt.savefig("fr_ack_delay_line.pdf", bbox_inches="tight")


if __name__ == "__main__":
    plot_rct_cdf()
    plot_throughput()
    plot_ebw_by_poisson()
    # plot_nb_ctl()
    # plot_smoothed_rtt_nb_ctl()
    # plot_by_loss()
    # plot_throughput_line()
    plot_by_block()
    # plot_violin_description()
    plot_loss_related()
    plot_ack_delay()