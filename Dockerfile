FROM python:3.11.11-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY data ./data
RUN pip install --no-cache-dir --no-deps .
ENTRYPOINT ["python", "-m", "yubi_audit"]
CMD ["--input", "data/sample_calls.jsonl", "--output", "reports/report.json"]
