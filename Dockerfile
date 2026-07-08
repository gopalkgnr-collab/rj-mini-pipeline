# Packages the ENTIRE pipeline into one reproducible container.
# Same pattern as your appeal-verification project: freeze Python
# version + libraries + code together so it runs identically anywhere.
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Default action: run the pipeline once. Override with e.g.
#   docker run rj-mini python3 src/ml/train.py
CMD ["python3", "run_pipeline.py"]
