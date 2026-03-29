import pandas as pd
import matplotlib.pyplot as plt

def create_chart(chart_json: dict):
    if not chart_json:
        return None

    df = pd.DataFrame(chart_json["data"])
    fig, ax = plt.subplots(figsize=(8, 5))

    if chart_json["type"] == "bar":
        ax.bar(df["label"], df["value"])
    elif chart_json["type"] == "line":
        ax.plot(df["label"], df["value"], marker="o")

    ax.set_title(chart_json.get("title", "Generated Chart"))
    ax.set_xlabel("Category")
    ax.set_ylabel("Value")
    plt.xticks(rotation=45)

    return fig
