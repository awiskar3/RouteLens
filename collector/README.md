# RouteLens collector

The collector is optional and intentionally not started by the API container.
Set `RIS_FILTER` to a bounded RIS Live path expression and run `python main.py`. The
queue has a hard limit and applies drop-oldest backpressure. Persisting events
to the API/database is the next collector integration step.
