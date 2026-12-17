
def analyze_futures(
    spot_price,
    futures_price,
    current_oi=None,
    previous_oi=None,
    current_price=None,
    previous_price=None,
    current_volume=None,
    average_volume=None
):

    try:
        spot = float(spot_price)
        futures = float(futures_price)

        if spot <= 0 or futures <= 0:
            raise ValueError("Invalid spot or futures price")

        premium = futures - spot
        premium_percent = (premium / spot) * 100

        result = {
            "spot_price": round(spot, 2),
            "futures_price": round(futures, 2),
            "premium": round(premium, 2),
            "premium_percent": round(premium_percent, 2),
            "oi_signal": "UNAVAILABLE",
            "volume_confirmation": "UNAVAILABLE",
            "interpretation": "INSUFFICIENT DATA"
        }

        if current_oi is not None and previous_oi is not None:

            oi_change = float(current_oi) - float(previous_oi)

            if previous_oi > 0:
                oi_change_percent = (
                    oi_change / float(previous_oi)
                ) * 100
            else:
                oi_change_percent = None

            result["oi_change"] = oi_change
            result["oi_change_percent"] = (
                round(oi_change_percent, 2)
                if oi_change_percent is not None
                else None
            )

            if current_price is not None and previous_price is not None:

                price_change = (
                    float(current_price) -
                    float(previous_price)
                )

                if price_change > 0 and oi_change > 0:
                    interpretation = "LONG BUILDUP"

                elif price_change < 0 and oi_change > 0:
                    interpretation = "SHORT BUILDUP"

                elif price_change > 0 and oi_change < 0:
                    interpretation = "SHORT COVERING"

                elif price_change < 0 and oi_change < 0:
                    interpretation = "LONG UNWINDING"

                else:
                    interpretation = "NEUTRAL"

                result["interpretation"] = interpretation

        if current_volume is not None and average_volume is not None:

            volume = float(current_volume)
            avg_volume = float(average_volume)

            if avg_volume > 0:
                volume_ratio = volume / avg_volume

                result["volume_ratio"] = round(
                    volume_ratio, 2
                )

                result["volume_confirmation"] = (
                    "HIGH" if volume_ratio >= 1.5
                    else "NORMAL"
                )

        return result

    except (TypeError, ValueError, ZeroDivisionError) as error:

        return {
            "interpretation": "ERROR",
            "reason": str(error)
        }
