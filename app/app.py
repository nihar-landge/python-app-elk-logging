import logging
import time
import random
import json
import os
from datetime import datetime

LOG_DIR = "/logs"
os.makedirs(LOG_DIR, exist_ok=True)

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "service": "sample-app",
            "message": record.getMessage(),
            "module": record.module,
        }
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_entry)

logger = logging.getLogger("sample-app")
logger.setLevel(logging.DEBUG)

# File handler — Filebeat will tail this
file_handler = logging.FileHandler(f"{LOG_DIR}/app.log")
file_handler.setFormatter(JSONFormatter())
logger.addHandler(file_handler)

# Console handler for visibility
console_handler = logging.StreamHandler()
console_handler.setFormatter(JSONFormatter())
logger.addHandler(console_handler)

ENDPOINTS = ["/api/users", "/api/orders", "/api/products", "/api/health", "/api/auth/login"]
METHODS = ["GET", "POST", "PUT", "DELETE"]
STATUS_CODES = [200, 200, 200, 201, 204, 400, 401, 403, 404, 500, 503]
USERS = ["user_101", "user_205", "user_312", "user_418", "anonymous"]

def simulate_request():
    endpoint = random.choice(ENDPOINTS)
    method = random.choice(METHODS)
    status = random.choice(STATUS_CODES)
    user = random.choice(USERS)
    latency_ms = random.randint(10, 2000)

    if status >= 500:
        logger.error(
            f"{method} {endpoint} {status} {latency_ms}ms user={user} | Internal server error"
        )
    elif status >= 400:
        logger.warning(
            f"{method} {endpoint} {status} {latency_ms}ms user={user} | Client error"
        )
    else:
        logger.info(
            f"{method} {endpoint} {status} {latency_ms}ms user={user} | OK"
        )

def simulate_background_job():
    jobs = ["email_dispatch", "report_generation", "cache_refresh", "db_cleanup"]
    job = random.choice(jobs)
    if random.random() < 0.15:
        logger.error(f"Background job [{job}] FAILED after 3 retries")
    else:
        logger.info(f"Background job [{job}] completed successfully")

def simulate_db_query():
    tables = ["users", "orders", "products", "sessions"]
    table = random.choice(tables)
    duration_ms = random.randint(1, 500)
    rows = random.randint(0, 10000)
    if duration_ms > 300:
        logger.warning(f"Slow query on table={table} duration={duration_ms}ms rows={rows}")
    else:
        logger.debug(f"Query on table={table} duration={duration_ms}ms rows={rows}")

if __name__ == "__main__":
    logger.info("Sample application started — ELK logging demo")
    logger.info("Log pipeline: app → Filebeat → Logstash → Elasticsearch → Kibana")

    while True:
        event_type = random.choices(
            ["request", "background_job", "db_query"],
            weights=[0.6, 0.2, 0.2]
        )[0]

        if event_type == "request":
            simulate_request()
        elif event_type == "background_job":
            simulate_background_job()
        else:
            simulate_db_query()

        time.sleep(random.uniform(0.3, 1.5))
