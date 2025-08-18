import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def plot_fcquic_vs_norm(filename, output, do_timer=True, xlim=None):
    # Read data.
    df = pd.read_csv(filename)
    
    colors = sns.color_palette("colorblind")
    fig, axs = plt.subplots(3, 1, sharex=True)

    if do_timer:
        cols = ["NORM", "TIMER"]
    else:
        cols = ["NORM"]
    sns.lineplot(df, x="TIME", y="y_MC", hue=df[cols].apply(tuple, axis=1), ax=axs[0], palette=colors, style=df[cols].apply(tuple, axis=1), errorbar=None)
    sns.lineplot(df, x="TIME", y="y_UC-DOWN", hue=df[cols].apply(tuple, axis=1), ax=axs[1], palette=colors, style=df[cols].apply(tuple, axis=1), errorbar=None)
    sns.lineplot(df, x="TIME", y="y_UC-UP", hue=df[cols].apply(tuple, axis=1), ax=axs[2], palette=colors, style=df[cols].apply(tuple, axis=1), errorbar=None)

    # Legend.
    axs[0].legend().set_visible(False)
    axs[1].legend().set_visible(False)
    axs[2].legend().set_visible(False)

    legend = fig.legend(fancybox=True, handletextpad=0.2, ncol=3, columnspacing=0.5, labels=["FCQUIC", " FCQUIC + ack delay=5ms", "NORM"])
    frame = legend.get_frame()
    frame.set_alpha(0.75)
    frame.set_color('white')
    frame.set_edgecolor('black')
    frame.set_boxstyle('Square', pad=0.1)

    # Labels.
    labels = ["Muticast S->R\n[Mbps]", "Unicast S->R\n[Mbps]", "Unicast R->S\n[Mbps]"]
    for (ax, label) in zip(axs, labels):
        ax.set_ylabel(label)
    axs[2].set_xlabel("Time [s]")
    if xlim is None:
        axs[2].set_xlim((-1, 100))
    else:
        axs[2].set_xlim(xlim)

    for ax in axs:
        ax.grid(True)
        ax.set_axisbelow(True)

    plt.savefig(output)


if __name__ == "__main__":
    plot_fcquic_vs_norm("local/output-loss-0-TIME.csv", output="fcquic_vs_norm_loss_0.pdf")
    plot_fcquic_vs_norm("local/output-loss-1-TIME.csv", output="fcquic_vs_norm_loss_1.pdf")
    plot_fcquic_vs_norm("local/output-failure-short-TIME.csv", output="fcquic_vs_norm_failure.pdf", do_timer=True, xlim=(-1, 30))
    plot_fcquic_vs_norm("local/output-failure-single-failure-TIME.csv", output="fcquic_vs_norm_failure_single.pdf", do_timer=True)