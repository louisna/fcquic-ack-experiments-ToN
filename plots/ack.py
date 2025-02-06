import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def plot_ack():
    fig, ax = plt.subplots()
    val = [500, 2]
    x = [0, 10]

    d = {"fc_timer": x, "nb_ack": val}
    df = pd.DataFrame(d)

    sns.barplot(df, x="fc_timer", y="nb_ack", ax=ax)
    ax.set_yscale("log")
    plt.savefig("nb_ack.pdf")

    
if __name__ == "__main__":
    plot_ack()