# runs-service

Stores LLM run traces per tenant in S3 and serves them over HTTP.

```
pip install -r requirements.txt
API_KEYS="dev-key:tenant-a" RUNS_BUCKET=runs-dev uvicorn app.main:app --reload
```
