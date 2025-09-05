import argparse
import re
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def parse_file(filename, fields = ["total_busy_duration", "max_busy_duration", "min_busy_duration", "elapsed"]):
    with open(filename) as fd:
        data = fd.read().split("\n")

    values_time = []
    for line in data:
        this_time = {}
        for field in fields:
            pattern = fr"{field}\s*([^,]+)"
            m = re.search(pattern, line)
            if m:
                # Convert to ms.
                v = m.group(1)[2:]
                if v[-2:] == "ms":
                    value = float(v[:-2])
                elif v[-2:] == "ns":
                    value = float(v[:-2]) / 1000000
                elif v[-2:] == "µs":
                    value = float(v[:-2]) / 1000
                elif v[-1] == "s":
                    value = float(v[:-2]) * 1000
                else:
                    value = float(v)
                this_time[field] = value
        if len(this_time) > 0:
            values_time.append(this_time)

    # Convert to pandas df.
    df = pd.DataFrame(values_time)
    return df


def plot_min_max(df):
    fig, ax = plt.subplots()

    # Get the business as a ratio.
    df["max_busy_ratio"] = df["max_busy_duration"] / df["elapsed"]
    df["min_busy_ratio"] = df["min_busy_duration"] / df["elapsed"]

    # Set elapsed as cumulative.
    df["elapsed_cumsum"] = df["elapsed"].cumsum()

    # Plot business.
    sns.lineplot(x=df["elapsed_cumsum"], y=df["max_busy_ratio"], ax=ax)
    sns.lineplot(x=df["elapsed_cumsum"], y=df["min_busy_ratio"], ax=ax)

    ax.legend()

    plt.savefig("business.pdf")


def plot_mean_busy(df_old, df_new):
    fig, ax = plt.subplots()

    # Get the idle ratio.
    field_y = "mean_idle_duration"
    for df in [df_old, df_new]:
        df[field_y] = df["total_idle_duration"] / df["total_idled_count"]
    
    field_x = "version"
    df_old[field_x] = "Old"
    df_new[field_x] = "New"

    df = pd.concat([df_old, df_new])
    df = df[df[field_y].notnull()]

    sns.boxplot(data=df, x=field_x, y=field_y, ax=ax, showfliers=False)

    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    ax.set_ylabel("Mean idle duration [ms]")
    plt.savefig("controller_idle.pdf")

    


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("filename_old")
    parser.add_argument("filename_new")
    args = parser.parse_args()

    df_old = parse_file(args.filename_old, fields=["total_idle_duration", "total_idled_count"])
    df_new = parse_file(args.filename_new, fields=["total_idle_duration", "total_idled_count"])

    plot_mean_busy(df_old, df_new)