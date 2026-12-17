
import os
import logging
import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.dates as mdates

from technical_indicators import calculate_indicators

log = logging.getLogger("GTI_PRO_V6")


def create_signal_chart(
    df,
    signal,
    output_dir="charts"
):

    if df is None or df.empty or not signal:
        return None

    try:
        data = calculate_indicators(df)

        if data.empty:
            return None

        os.makedirs(output_dir, exist_ok=True)

        symbol = signal.get("symbol", "UNKNOWN")
        timeframe = signal.get("timeframe", "UNKNOWN")

        safe_name = "".join(
            c if c.isalnum() else "_"
            for c in f"{symbol}_{timeframe}"
        )

        file_path = os.path.join(
            output_dir,
            f"{safe_name}.png"
        )

        fig, ax = plt.subplots(
            figsize=(14, 8)
        )

        # Candlesticks
        x_values = mdates.date2num(
            data["timestamp"]
        )

        if len(x_values) > 1:
            candle_width = (
                min(
                    x_values[i + 1] - x_values[i]
                    for i in range(len(x_values) - 1)
                ) * 0.65
            )
        else:
            candle_width = 0.0005

        for x, (_, row) in zip(
            x_values,
            data.iterrows()
        ):

            rising = row["close"] >= row["open"]
            color = "green" if rising else "red"

            ax.vlines(
                x,
                row["low"],
                row["high"],
                color=color,
                linewidth=1
            )

            bottom = min(
                row["open"], row["close"]
            )

            height = abs(
                row["close"] - row["open"]
            )

            ax.bar(
                x,
                max(height, 0.001),
                bottom=bottom,
                width=candle_width,
                color=color,
                align="center"
            )

        # Indicator lines
        ax.plot(
            x_values,
            data["EMA_9"],
            label="EMA 9",
            linewidth=1
        )

        ax.plot(
            x_values,
            data["EMA_21"],
            label="EMA 21",
            linewidth=1
        )

        ax.plot(
            x_values,
            data["VWAP"],
            label="VWAP",
            linewidth=1
        )

        # Trade levels
        levels = [
            ("entry", "Entry"),
            ("stop_loss", "Stop Loss"),
            ("target_1", "Target 1"),
            ("target_2", "Target 2"),
            ("target_3", "Target 3")
        ]

        for key, label in levels:

            value = signal.get(key)

            if value is not None:
                ax.axhline(
                    float(value),
                    linestyle="--",
                    linewidth=1,
                    label=f"{label}: {value}"
                )

        ax.set_title(
            f"GTI PRO V6 AI | {symbol} | {timeframe}\n"
            f"{signal.get('signal', 'N/A')} | "
            f"Score: {signal.get('score', 0)}/100"
        )

        ax.set_xlabel("Time")
        ax.set_ylabel("Price")

        ax.xaxis_date()
        ax.xaxis.set_major_formatter(
            mdates.DateFormatter("%d-%b %H:%M")
        )

        ax.legend(loc="best")
        ax.grid(alpha=0.2)

        fig.autofmt_xdate()
        fig.tight_layout()

        fig.savefig(
            file_path,
            dpi=140
        )

        plt.close(fig)

        log.info("Chart saved: %s", file_path)

        return file_path

    except Exception:
        log.exception(
            "Chart generation failed for %s",
            signal.get("symbol", "UNKNOWN")
        )

        plt.close("all")
        return None
