from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
import time
import uuid

app = FastAPI()

# Startup time
start_time = time.time()

# Store logs in memory
logs = []

# Prometheus counter
http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests"
)

# Middleware runs before every request
@app.middleware("http")
async def log_requests(request: Request, call_next):

    request_id = str(uuid.uuid4())

    http_requests_total.inc()

    log = {
        "level": "INFO",
        "ts": time.time(),
        "path": request.url.path,
        "request_id": request_id
    }

    logs.append(log)

    # keep only last 100 logs
    if len(logs) > 100:
        logs.pop(0)

    response = await call_next(request)

    return response


@app.get("/work")
def work(n: int):

    # Simulate work
    for _ in range(n):
        pass

    return {
        "email": "21f1002187@ds.study.iitm.ac.in",
        "done": n
    }


@app.get("/healthz")
def health():

    return {
        "status": "ok",
        "uptime_s": time.time() - start_time
    }


@app.get("/logs/tail")
def tail(limit: int = 10):

    return logs[-limit:]


@app.get("/metrics")
def metrics():

    return PlainTextResponse(
        generate_latest().decode(),
        media_type=CONTENT_TYPE_LATEST
    )