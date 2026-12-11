FROM python:3.12-slim

WORKDIR /app

# Install dependencies first so this step is cached between code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the pipeline code, sample data, and tests
COPY penguins_etl/ penguins_etl/
COPY data/ data/
COPY tests/ tests/
COPY pytest.ini .

# Default command: run the full pipeline (writes to /app/output)
CMD ["python", "-m", "penguins_etl.pipeline"]
