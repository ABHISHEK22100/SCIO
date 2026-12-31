# Notebooks

Exploratory work for this rebuild lives in the reproducible pipeline, not in a long notebook trail.

- `pipelines/download_data.py` fetches the public Olist CSVs.
- `pipelines/build_artifacts.py` builds features, trains the compared models, and writes the measured artifacts the desk reads.

Re-run the build after changing a feature or a split. The Methods page and `data/artifacts/metrics.json` are the record of the latest measured results.
