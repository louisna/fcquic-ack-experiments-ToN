import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def plot_fcquic_vs_norm(filename, output, do_timer=True):
    # Read data.
    df = pd.read_csv(filename)
    
    fig, axs = plt.subplots(3, 1, sharex=True)

    if do_timer:
        cols = ["NORM", "TIMER"]
    else:
        cols = ["NORM"]
    sns.lineplot(df, x="TIME", y="y_MC", hue=df[cols].apply(tuple, axis=1), ax=axs[0])
    sns.lineplot(df, x="TIME", y="y_UC-DOWN", hue=df[cols].apply(tuple, axis=1), ax=axs[1])
    sns.lineplot(df, x="TIME", y="y_UC-UP", hue=df[cols].apply(tuple, axis=1), ax=axs[2])

    plt.savefig(output)


if __name__ == "__main__":
    plot_fcquic_vs_norm("local/output-TIME.csv", output="fcquic_vs_norm_loss_0.pdf")
    plot_fcquic_vs_norm("local/output-loss-TIME.csv", output="fcquic_vs_norm_loss_1.pdf")
    plot_fcquic_vs_norm("local/output-failure-10-TIME.csv", output="fcquic_vs_norm_failure.pdf", do_timer=False)