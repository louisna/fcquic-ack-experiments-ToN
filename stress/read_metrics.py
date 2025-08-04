import argparse
import re
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def parse_file(filename):
    with open(filename) as fd:
        data = fd.read().split("\n")
    
    fields = ["total_busy_duration", "max_busy_duration", "min_busy_duration", "elapsed"]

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
                    print("Unknown: ", v)
                this_time[field] = value
        if len(this_time) > 0:
            values_time.append(this_time)

    # Convert to pandas df.
    df = pd.DataFrame(values_time)
    return df


def plot_metrics(df):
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("filename")
    args = parser.parse_args()

    df = parse_file(args.filename)
    plot_metrics(df)