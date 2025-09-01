import matplotlib.pyplot as plt
import os
import seaborn as sns


def read_file(filename, tcp=False):
    with open(filename) as fd:
        data = fd.read().split("\n")
    
    res = list()
    for i, line in enumerate(data):
        if len(line) == 0: continue
        if tcp and i < 6: continue
        try:
            tab = line.strip().split(" ")
            idx = -8
            if tcp:
                idx = -2
            factor = 1
            if tab[idx + 1].startswith("Kbits"):
                factor *= 0.001
            print(tab)
            res.append(float(tab[idx]) * factor)
        except Exception:
            continue
    return res


def plot_wifi_perf(directory):
    filenames = ["uc_1", "uc_2_1", "uc_2_2", "out_uc_3_1", "out_uc_3_2", "out_uc_3_3", "mc_pure", "mc2uc_1", "mc2uc_2", "out_mc_3_1", "out_mc_3_2", "out_mc_3_3", "out_tcp_3_1", "out_tcp_3_2", "out_tcp_3_3", "out_tcp_4_1", "out_tcp_4_2", "out_tcp_4_3", "out_tcp_4_4", "out_mc_4_1", "out_mc_4_2", "out_mc_4_3", "out_mc_4_4"]
    labels = ["UC 1 Recv", "UC 2 Recv", "UC 2 Recv", "UC 3 Recv", "UC 3 Recv", "UC 3 Recv", "MC", "MC-2-UC 2 Recv", "MC-2-UC 2 Recv", "MC-2-UC 3 Recv", "MC-2-UC 3 Recv", "MC-2-UC 3 Recv", "TCP 3 Recv", "TCP 3 Recv", "TCP 3 Recv", "TCP 4 Recv", "TCP 4 Recv", "TCP 4 Recv", "TCP 4 Recv", "MC-2-UC 4 Recv", "MC-2-UC 4 Recv", "MC-2-UC 4 Recv", "MC-2-UC 4 Recv"]

    data = dict()
    for filename, label in zip(filenames, labels):
        tcp = label.startswith("TCP")
        res = read_file(os.path.join(directory, f"{filename}.txt"), tcp)
        
        l = data.get(label, list())
        l += res
        data[label] = l
    
    fig, ax = plt.subplots()

    print(data)

    colors = sns.color_palette("colorblind")
    sns.boxplot(data=data, ax=ax, palette=colors)
    ax.set_xticklabels(list(data.keys()), rotation=45)
    ax.set_xlabel("Iperf experiment")
    ax.set_ylabel("Throughput [Mbps]")
    ax.set_title("UDP Iperf with 2 receivers (Very early results!)")
    ax.grid(True)
    ax.set_axisbelow(True)
    
    plt.savefig("wifi.pdf")



if __name__ == "__main__":
    directory = "initial_results"

    plot_wifi_perf(directory)