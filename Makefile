install:
	python -m pip install -e .

run:
	python -m yubi_audit --input data/sample_calls.jsonl --output reports/report.json

test:
	python -m unittest discover -s tests -v

benchmark:
	python -m yubi_audit.benchmark --calls 10000
