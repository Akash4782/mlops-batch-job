# MLOps Batch Job

## Local Run

python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

## Docker

docker build -t mlops-task .
docker run --rm mlops-task

## Example Output

{
 "version": "v1",
 "rows_processed": 9996,
 "metric": "signal_rate",
 "value": 0.4991,
 "latency_ms": 26,
 "seed": 42,
 "status": "success"
}