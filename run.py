import argparse
import logging
import yaml
import numpy as np
import pandas as pd
import os
import time
import json


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()

    logging.basicConfig(
        filename=args.log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    logging.info("Job started")

    # start timer
    start_time = time.time()

    try:

        # -----------------------
        # Load config
        # -----------------------
        with open(args.config, "r") as f:
            config = yaml.safe_load(f)

        required_fields = ["seed", "window", "version"]

        for field in required_fields:
            if field not in config:
                raise ValueError(f"Missing config field: {field}")

        np.random.seed(config["seed"])

        logging.info(
            f"Config loaded: seed={config['seed']}, window={config['window']}, version={config['version']}"
        )

        # -----------------------
        # Load dataset
        # -----------------------
        if not os.path.exists(args.input):
            raise FileNotFoundError("Input file not found")

        df = pd.read_csv(args.input)

        if df.empty:
            raise ValueError("CSV file is empty")

        if "close" not in df.columns:
            raise ValueError("Missing required column: close")

        logging.info(f"Rows loaded: {len(df)}")


        window = config["window"]

        df["rolling_mean"] = df["close"].rolling(window=window).mean()

        df = df.dropna()

        logging.info("Rolling mean computed successfully")


        df["signal"] = np.where(df["close"] > df["rolling_mean"], 1, 0)

        logging.info("Signal generation completed")



        rows_processed = len(df)

        signal_rate = df["signal"].mean()

        latency_ms = int((time.time() - start_time) * 1000)

        metrics = {
            "version": config["version"],
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": round(float(signal_rate), 4),
            "latency_ms": latency_ms,
            "seed": config["seed"],
            "status": "success"
        }

        # write metrics file
        with open(args.output, "w") as f:
            json.dump(metrics, f, indent=2)

        logging.info(f"Metrics summary: {metrics}")
        logging.info("Job completed successfully")

        # print metrics to stdout
        print(json.dumps(metrics))

    except Exception as e:

        logging.error(str(e))

        error_metrics = {
            "version": "v1",
            "status": "error",
            "error_message": str(e)
        }

        with open(args.output, "w") as f:
            json.dump(error_metrics, f, indent=2)

        print(json.dumps(error_metrics))


if __name__ == "__main__":
    main()