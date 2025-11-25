from utils import *
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt


def plot_study():
    type_network = [4, 6, 3, 2, 1]
    multicast = [6, 7, 3]
    interest_multicast = [9, 5]
    values = [type_network, multicast, interest_multicast]

    fig, axs = plt.subplots(1, 3)
    colors = sns.color_palette("colorblind")

    for ax, value in zip(axs, values):
        ax.bar(list(range(len(value))), value, edgecolor="white", color=colors[0])
        ax.grid(True)
        ax.set_axisbelow(True)

    # Labels.
    labels_0 = ["Acad", "Other", "IXP", "ISP", "CDN"]
    labels_1 = ["Yes", "No", "Disc."]
    labels_2 = ["Yes", "No"]
    labels = [labels_0, labels_1, labels_2]
    lims = [(0, 7), (0, 8), (0, 10)]
    yticks = [[0, 2, 4, 6], [0, 2, 4, 6], [0, 2, 4, 6, 8]]
    titles = ["Network type", "Multicast support", "Interest"]

    for ax, label, lim, ytick, title in zip(axs, labels, lims, yticks, titles):
        ax.set_xticks(list(range(len(label))))
        ax.set_xticklabels(label, rotation=40)
        ax.set_ylim(lim)
        ax.set_yticks(ytick)
        ax.set_title(title)

    plt.savefig("study.pdf", bbox_inches="tight")


if __name__ == "__main__":
    latexify(fig_height=FIG_HEIGHT / 2, nb_subplots_line=2, columns=1)
    plot_study()