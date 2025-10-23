import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import os
from utils import *
import csv
from mpl_toolkits.axes_grid1 import make_axes_locatable


def read_directories(root, prefix="res-", parse_qlog=False):
    data = list()

    for d in os.listdir(root):
        if not d.startswith(prefix): continue
        print(d)

        tab = d.split("-")
        if tab[1] == "True":
            unicast = "QUIC"
        else:
            unicast = "FCQUIC"
        size = int(tab[2])
        nb_recv = int(tab[3])
        delay = int(tab[4])
        repeat = int(tab[5])

        if parse_qlog == 1:
            # Use blazingqlog to get the time of fin.
            cmd = f'parallel -j 5 "blazingqlog" "{{1}}" "--pattern data/frames/fin -c" "{{1}}.csv" ::: $(find {os.path.join(root, d)} | grep "sqlog$") '
            os.system(cmd)

        # Read the last line of the file.
        for filename in os.listdir(os.path.join(root, d)):
            if parse_qlog == 1:
                if filename[-4:] != ".csv": continue
                try:
                    with open(os.path.join(root, d, filename)) as fd:
                        csv_data = [i for i in csv.reader(fd)]
                        data.append([unicast, size, nb_recv, float(csv_data[-1][0]), delay, repeat])
                except Exception as e:
                    print(f"Impossible to get the fin of file {filename}")
            elif parse_qlog >= 2:
                if filename[-4:] != ".log": continue
                if parse_qlog == 3 and unicast == "QUIC":
                    if not filename.startswith("log-server"): continue
                    try:
                        with open(os.path.join(root, d, filename)) as fd:
                            data_lines = fd.read().split("\n")
                            # First line is start.
                            start = int(data_lines[0].split(" ")[-1])
                            # Last line should be the last join.
                            end = int(data_lines[-2].split(" ")[-1])
                            time_spend = (end - start)  # Already is millis.
                            data.append([unicast, size, nb_recv, time_spend, delay, repeat])
                            print(time_spend)
                    except Exception as e:
                        print(f"Cannot parse 3 filename: {filename}")
                else:
                    try:
                        with open(os.path.join(root, d, filename)) as fd:
                            data_lines = fd.read().split("\n")
                            for line in data_lines:
                                if line.startswith("End of transfer"):
                                    tab = line.split(" ")
                                    if unicast == "QUIC":
                                        time_spend = float(tab[-1])
                                    else:
                                        # time_spend = float(tab[7][:-1])  # This including overhead
                                        time_spend = float(tab[-1])
                                    data.append([unicast, size, nb_recv, time_spend, delay, repeat])
                                    break

                    except Exception as e:
                        print(f"Cannot parse file {filename}: {e}")
            else:
                with open(os.path.join(root, d, filename)) as fd:
                    line = fd.read().split("\n")[-2]
                    time_spend = float(line.split(",")[0].split(":")[1])
                    data.append([unicast, size, nb_recv, time_spend, delay, repeat])
        

    df = pd.DataFrame(data, columns=["Proto", "Size", "Nb", "RCT", "Delay", "Repeat"])

    return df


# Parse tshark result.
def parse_tshark(filename, name, nb_recv, stop_at=None):
    with open(filename) as fd:
        data = fd.read().split("\n")
    
    # Need to skip the first 12 lines.
    data = data[12:-2]
    
    # The data is by Bps.
    res = list()
    for i, line in enumerate(data):
        if stop_at is not None and i >= stop_at: break
        res.append((name, i, int(line.split(" ")[-2]) * 8 / 1000000, nb_recv))
    
    return res


# Plot tshark bandwidth of the source.
def plot_throughput_source(directory, nb_recv, stop_at=60):
    # Each directory should contain a "output-mc.txt" file and "output-X.txt" files with X being an ID starting at 0.
    res = parse_tshark(os.path.join(directory, "source.pcap-mc.txt"), "MC", nb_recv, stop_at)

    filepath = os.path.join(directory, f"source.pcap-uc-down.txt")
    v = parse_tshark(filepath, f"UC", nb_recv, stop_at)

    res = res + v
    
    fig, ax = plt.subplots()

    df = pd.DataFrame(res, columns=["Path", "Time", "Nb Recv", "Bw"])
    colors = sns.color_palette("colorblind")
    sns.lineplot(data=df, x="Time", y="Bw", ax=ax, hue="Path", palette=colors, style="Path", size="Path")

    ax.set_title(directory)

    tab = directory.split("-")
    plt.savefig(f"throughput-{tab[-2]}-{tab[-1]}.pdf", bbox_inches="tight")


def plot_duration(df: pd.DataFrame):
    colors = sns.color_palette("colorblind")
    
    fig, (ax, ax2) = plt.subplots(1, 2)
    fig.tight_layout()

    # Plot theoretical values.
    MAX_UC = 25 * 2
    MAX_MC = 25 * 2
    SIZE = 160
    data = list()
    for i in range(1, 81):
        # Unicast: divided by 2.
        uc_bw = MAX_UC / (i * 2)
        uc = SIZE / uc_bw
        data.append(["UC th", SIZE, i, uc, 0])
                                                                       
        # Multicast: +1.
        # Unicast: divided by 2.
        mc_bw = MAX_MC / (i + 1)
        mc = SIZE / mc_bw
        data.append(["MC th", SIZE, i, mc, 0])

        # Unicast adjusted.
        # uc_bw = (MAX_UC - i * 0.1) / (i * 2)
        # uc = SIZE / uc_bw
        # data.append(["UC th adj", SIZE, i, uc, 0])

        # Multicast adjusted.
        mc_bw = (MAX_MC) / ((i - 1) * 0.14 + i + 1)
        mc = SIZE / mc_bw
        data.append(["MC th adj", SIZE, i, mc, 0])
    idx = df.groupby(["Proto", "Delay", "Nb", "Size", "Repeat"])["RCT"].transform(max) == df["RCT"]

    df["RCT"] /= 1000
    sns.lineplot(data=df[idx], hue="Proto", x="Nb", y="RCT", ax=ax, palette=colors, style="Proto", markers=True, markersize=MARKERSIZE, legend=None, linewidth=LINEWIDTH, errorbar=None)

    dfth = pd.DataFrame(data, columns=["Proto", "Size", "Nb", "RCT", "Delay"])

    # On the first axis, only plot for the first 4 receivers.
    sns.lineplot(data=dfth[dfth["Nb"] < 5], hue="Proto", x="Nb", y="RCT", ax=ax, palette=colors[3:], style="Proto", legend=None, linewidth=LINEWIDTH)

    # On the second axis, we plot the large-scale view.
    sns.lineplot(data=dfth, hue="Proto", x="Nb", y="RCT", ax=ax2, palette=colors[3:], style="Proto", legend=None, linewidth=LINEWIDTH)

    # Repeat the plot so that the "real" values is shown on top.
    sns.lineplot(data=df[idx], hue="Proto", x="Nb", y="RCT", ax=ax, palette=colors, style="Proto", markers=True, markersize=MARKERSIZE, legend=None, linewidth=LINEWIDTH)

    ax.set_xlabel("Number of receivers")
    ax.set_ylabel("RCT [s]")
    ax.grid(True)
    ax.set_axisbelow(True)
    ax.set_xticks(list(range(1, 5)))

    ax2.set_xlabel("Number of receivers")
    ax2.set_ylabel("RCT [s]")
    ax2.grid(True)
    ax2.set_axisbelow(True)
    ax2.set_xticks([1] + list(range(10, 81, 10)))

    labels = ["QUIC", "FCQUIC", r"UC$_{th}$", "_", r"MC2UC$_{th}$", "_", r"MC2UC$_{th, adj}$"]
    legend = fig.legend(ncols=5, fancybox=True, handletextpad=0.2, ncol=1, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.955, 1.08))
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    plt.savefig("rct.pdf", bbox_inches="tight")


def plot_throughput_source_cum(root, stop_at=60, unicast=False):
    file_labels = [("MC", "mc"), (r"UC S$\rightarrow$R", "uc-down"), (r"UC R$\rightarrow$S", "uc-up")]
    
    res = list()
    for subdir in os.listdir(root):
        if not subdir.startswith(f"res-{unicast}"): continue
        nb_recv = subdir.split("-")[3]
        for label, file_ext in file_labels:
            filepath = os.path.join(root, subdir, f"source.pcap-{file_ext}.txt")
            tmp = parse_tshark(filepath, label, nb_recv, stop_at) 

            # Compute the average bandwidth by receiver.
            tmp = [(name, i, bw / (int(nb_recv) if unicast or label != "MC" else 1), nb_recv) for (name, i, bw, nb_recv) in tmp]

            res += tmp
    
    fig, ax = plt.subplots()

    df = pd.DataFrame(res, columns=["Path", "Time", "Bw", "Nb Recv"])
    df = df[df["Bw"] > 0]
    colors = sns.color_palette("colorblind")

    # Do a broken axis.
    # See my previous code: https://forge.uclouvain.be/inl/multicast-quic/flexicast-experiments/-/blob/http3/plots/plot.py?ref_type=heads.
    # Break the yaxis of the first plot to have more visibility.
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

    # Filter out data.
    if unicast:
        colors = COLORS_SEQUENTIAL_3[1:]
    else:
        colors = COLORS_SEQUENTIAL_3
    sns.boxplot(data=df, x="Nb Recv", y="Bw", hue="Path", order=list(range(1, 5)), ax=ax, showfliers=False, palette=colors, legend=None)
    sns.boxplot(data=df, x="Nb Recv", y="Bw", hue="Path", order=list(range(1, 5)), ax=ax2, showfliers=False, palette=colors)

    ax2.set_ylim((5, 30))
    ax.set_ylim((0, 0.5))

    ax.grid()
    ax2.grid()
    ax2.set_ylabel("")
    ax.set_axisbelow(True)
    ax.set_ylabel("Throughput/Recv [Mbps]")
    ax.yaxis.set_label_coords(-0.07,1.02)
    ax.set_xlabel("Number of receivers")

    # Legend.
    handles, labels = ax.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    legend = ax2.legend(handles2 + handles, labels2 + labels, fancybox=True, handletextpad=0.2, columnspacing=0.5, bbox_to_anchor=(0.29, 1.0), ncol=3)
    frame = legend.get_frame()
    frame.set_alpha(0.75)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    
    plt.savefig(f"throughput-{unicast}.pdf", bbox_inches="tight")


if __name__ == "__main__":
    df = read_directories(root=".", parse_qlog=3)
    # print(df)
    latexify(fig_height=FIG_HEIGHT, nb_subplots_line=1, columns=2)
    plot_duration(df)

    # plot_throughput_source("res-False-20000000-4-0", 4, stop_at=28)
    plot_throughput_source_cum(".")
    plot_throughput_source_cum(".", unicast=True)