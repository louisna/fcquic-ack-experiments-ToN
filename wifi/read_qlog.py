import os
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from utils import *


def read_dir(root):
    """
    Returns a list of all the CSV files.
    """
    data = list()

    for d in os.listdir(root):
        this_dir = list()
        # Only get flexicast.
        if not d.startswith("res-"): continue

        # Get the infos.
        tab = d.split("-")
        if tab[1] == "False":
            unicast = "FCQUIC"
        else:
            unicast = "QUIC"
        size = int(tab[2])
        nb_recv = int(tab[3])
        timer = int(tab[4])
        repeat = int(tab[5])

        for filename in os.listdir(os.path.join(root, d)):
            if not filename[-4:] == ".csv": continue
            if filename.startswith("server-"): continue
            this_dir.append(os.path.join(root, d, filename))
        
        data.append((unicast, size, nb_recv, timer, this_dir, repeat))
    
    return data


# Get the number of similar losses here.
# First, need to filter the packet numbers of the unicast path.
def get_correlation(data):
    result_total = list()
    correlation_total = list()
    for unicast, size, nb_recv, timer, files, repeat in data:
        recv_pn_list = list()
        for filepath in files:
            df = pd.read_csv(filepath)

            # Try to filter out the packet numbers from the unicast path.
            # We do this by removing entries where the difference with the number just before is huge.
            pn_list = list(df["packet_number"])
            filtered_pn = list()
            current_max = 0
            for pn in pn_list:
                if pn + 300 < current_max: continue
                filtered_pn.append(pn)
                current_max = max(current_max, pn)

            recv_pn_list.append(set(filtered_pn))
    
        # Compute the missing packet_numbers.
        missing_pn_list = list()
        for i_recv, recv_pn in enumerate(recv_pn_list):
            missing_pn = set()
            max_pn = max(recv_pn)
            for i in range(max_pn + 1):
                if i not in recv_pn:
                    missing_pn.add(i)
            
            missing_pn_list.append(missing_pn)
        
        # Finally, compute the intersection.
        total_lost = list()
        intersection = missing_pn_list[0].intersection(*missing_pn_list[1:])
        for missing_pn in missing_pn_list:
            total_lost.append(len(missing_pn))
        for i in range(len(missing_pn_list)):
            for j in range(len(missing_pn_list)):
                print(len(missing_pn_list[i].intersection(missing_pn_list[j])), end=" ")
                # Also the correlation if this is with 4 receivers and multicast.
                if unicast == "FCQUIC" and nb_recv == 4:
                    if i == j:
                        correlation_total.append((i, j, repeat, 0))
                    else:
                        correlation_total.append((i, j, repeat, len(missing_pn_list[i].intersection(missing_pn_list[j]))))
        print(f"\n For stats Flexicast: {unicast}; size: {size}; nb_recv: {nb_recv}; timer: {timer}. Losses per receiver: {total_lost}. Total losses: {sum(total_lost)}. Intersection: {len(intersection)}")

        result_total.append((unicast, size, nb_recv, timer, repeat, sum(total_lost)))

    # Now plot the figure.
    mosaic = "AB;AC;AD"
    fig = plt.figure(layout="constrained")
    axs = fig.subplot_mosaic(mosaic)
    shift = 0.1
    cbar_ax = fig.add_axes([.91 + shift, .175, .03, .815])

    # Cumulated number of losses.
    labels = ["QUIC"] + ["_"] * (7 * 4 + 6) + ["FCQUIC"]
    df = pd.DataFrame(result_total, columns=["Proto", "Size", "Recv", "Timer", "Repeat", "Lost"])
    g = sns.boxplot(data=df, ax=axs["A"], x="Recv", y="Lost", hue="Proto", legend=False, palette=COLORS_SEQUENTIAL_3[1:], linewidth=1.5)

    # Legend.
    handles, _ = axs["A"].get_legend_handles_labels()
    legend = fig.legend(handles, ncols=1, fancybox=True, handletextpad=0.2, columnspacing=0.5, labels=labels, bbox_to_anchor=(0.34, 0.94))
    frame = legend.get_frame()
    frame.set_alpha(1)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    # Heatmap of correlation of losses.
    df2 = pd.DataFrame(correlation_total, columns=["ID1", "ID2", "Repeat", "Corr"])
    axs_heatmap = ["B", "C", "D"]
    max_corr = df2["Corr"].max()
    for i_repeat in range(3):
        data = df2[df2["Repeat"] == i_repeat][["ID1", "ID2", "Corr"]]
        data = data.pivot(index="ID1", columns="ID2", values="Corr")
        sns.heatmap(data=data, ax=axs[axs_heatmap[i_repeat]], vmin=0, vmax=max_corr, cmap="crest", cbar_ax=None if i_repeat > 0 else cbar_ax, cbar=i_repeat == 0)
        axs[axs_heatmap[i_repeat]].set_xlabel("")
        axs[axs_heatmap[i_repeat]].set_ylabel("")
        axs[axs_heatmap[i_repeat]].set_title(rf"\#{i_repeat + 1}", fontsize=12)
        axs[axs_heatmap[i_repeat]].set_yticks([0.5 + i for i in range(4)])
        axs[axs_heatmap[i_repeat]].set_yticklabels(list(range(4)))
    axs["D"].set_xlabel("Receiver ID")
    axs["C"].set_ylabel("Receiver ID")
    axs["B"].set_xticklabels([])
    axs["C"].set_xticklabels([])
    axs["A"].yaxis.grid(True)

    plt.savefig("losses.pdf", bbox_inches="tight")

if __name__ == "__main__":
    data = read_dir(".")
    latexify(fig_height=FIG_HEIGHT, nb_subplots_line=1, columns=2)
    get_correlation(data)