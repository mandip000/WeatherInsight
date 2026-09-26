"""
visualization.py — builds every Matplotlib graph, styled to match the
navy dashboard theme. build_*_figure() functions return a Figure that
main.py embeds directly into the Visualizations page. Every figure is
also saved as a PNG into graphs/ via save_figure().
"""

import os
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt

import config

plt.rcParams.update({
    "figure.facecolor": config.CARD_COLOR,
    "axes.facecolor": config.CARD_COLOR,
    "axes.edgecolor": config.MUTED_COLOR,
    "axes.labelcolor": config.FG_COLOR,
    "xtick.color": config.MUTED_COLOR,
    "ytick.color": config.MUTED_COLOR,
    "text.color": config.FG_COLOR,
    "grid.color": config.CARD_BORDER,
    "font.family": "sans-serif",
})


def save_figure(fig, filename):
    os.makedirs(config.GRAPH_FOLDER, exist_ok=True)
    path = os.path.join(config.GRAPH_FOLDER, filename)
    fig.savefig(path, facecolor=fig.get_facecolor())
    return path


def build_temperature_figure(df):
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    ax.plot(df["timestamp"], df["temperature"], color=config.ACCENT_COLOR, marker="o")
    stats = f"avg {df['temperature'].mean():.1f}°C   min {df['temperature'].min():.1f}°C   max {df['temperature'].max():.1f}°C"
    ax.set_title(f"Temperature Trend\n{stats}", fontsize=11)
    ax.set_xlabel("Date/Time")
    ax.set_ylabel("Temperature (°C)")
    ax.grid(True, linewidth=0.3)
    fig.autofmt_xdate()
    fig.tight_layout()
    save_figure(fig, "temperature_trend.png")
    return fig


def build_humidity_figure(df):
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    ax.plot(df["timestamp"], df["humidity"], color=config.TEAL_ICON, marker="o")
    stats = f"avg {df['humidity'].mean():.0f}%   min {df['humidity'].min():.0f}%   max {df['humidity'].max():.0f}%"
    ax.set_title(f"Humidity Trend\n{stats}", fontsize=11)
    ax.set_xlabel("Date/Time")
    ax.set_ylabel("Humidity (%)")
    ax.grid(True, linewidth=0.3)
    fig.autofmt_xdate()
    fig.tight_layout()
    save_figure(fig, "humidity_trend.png")
    return fig


def build_weather_analysis_figure(df):
    """Combined dashboard: Temperature vs Humidity (scatter) + Weather Condition Distribution (bar)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6))

    ax1.scatter(df["temperature"], df["humidity"], color=config.ACCENT_COLOR, edgecolors=config.TEAL_ICON)
    ax1.set_title("Temperature vs Humidity")
    ax1.set_xlabel("Temperature (°C)")
    ax1.set_ylabel("Humidity (%)")
    ax1.grid(True, linewidth=0.3)

    counts = df["weather_condition"].value_counts()
    ax2.bar(counts.index, counts.values, color=config.TEAL_ICON)
    ax2.set_title("Weather Condition Distribution")
    ax2.set_xlabel("Weather Condition")
    ax2.set_ylabel("Occurrences")

    fig.suptitle("Weather Analysis Dashboard", fontsize=13, color=config.FG_COLOR)
    fig.tight_layout()
    save_figure(fig, "weather_analysis.png")
    return fig


def build_prediction_figure(df, predicted_value):
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    ax.plot(range(len(df)), df["temperature"], color=config.ACCENT_COLOR,
            linestyle="-", marker="o", label="Actual")
    ax.axhline(y=predicted_value, color=config.ALERT_COLOR, linestyle="--",
               label=f"Predicted: {predicted_value:.1f}°C")
    ax.set_title("Actual vs Predicted Temperature")
    ax.set_xlabel("Record Number")
    ax.set_ylabel("Temperature (°C)")
    ax.legend()
    ax.grid(True, linewidth=0.3)
    fig.tight_layout()
    save_figure(fig, "prediction.png")
    return fig
