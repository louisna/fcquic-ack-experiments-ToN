import matplotlib.pyplot as plt
import seaborn as sns
import argparse
import pandas as pd


def plot_throughput(args):
    fig, axs = plt.subplots(3, 1, sharex=True, figsize=(6, 6))

    linestyles = ["-", "--", ":"]
    markers = ["s", "^"]
    markevery = 25
    markeredgecolor = "white"

    df = pd.read_csv(args.filename)
    by_timer = df.groupby("TIMER")
    for i, (timer, data) in enumerate(by_timer):
        by_nb_clients = data.groupby("NB_CLIENTS")
        for j, (nb_clients, data_client) in enumerate(by_nb_clients):
            # MC down.
            filtered_data = data_client[data_client[["time", "y_MC-RATE"]].notnull().all(1)]
            axs[0].plot(filtered_data["time"], filtered_data["y_MC-RATE"] / 1000000000, label=f"#clients: {nb_clients}, timer: {timer}ms", linestyle=linestyles[j], marker=markers[i], markevery=markevery, markeredgecolor=markeredgecolor)

            # UC down.
            filtered_data = data_client[data_client[["time", "y_UC-RATE"]].notnull().all(1)]
            axs[1].plot(filtered_data["time"], filtered_data["y_UC-RATE"] / 1000000, label=f"{nb_clients}, {timer}", linestyle=linestyles[j], marker=markers[i], markevery=markevery, markeredgecolor=markeredgecolor)

            # UC up.
            filtered_data = data_client[data_client[["time", "y_CLIENT-RATE"]].notnull().all(1)]
            axs[2].plot(filtered_data["time"], filtered_data["y_CLIENT-RATE"] / 1000000, label=f"{nb_clients}, {timer}", linestyle=linestyles[j], marker=markers[i], markevery=markevery, markeredgecolor=markeredgecolor)

    axs[0].legend(ncol=2, loc=(0, 1.3))
    axs[0].set_title("Multicast down")
    axs[1].set_title("Unicast down")
    axs[2].set_title("Unicast up")
    for ax in axs:
        ax.yaxis.grid(True)
        ax.set_axisbelow(True)
    axs[0].set_ylabel("Throughput [Gbps]")
    axs[1].set_ylabel("Throughput [Mbps]")
    axs[2].set_ylabel("Throughput [Mbps]")
    axs[2].set_xlabel("Time [s]")
    axs[2].set_xticklabels([" "] * 5)
    plt.savefig("test.pdf", bbox_inches="tight")



if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("filename", help="Path to the csv filename")
    args = parser.parse_args()

    plot_throughput(args)