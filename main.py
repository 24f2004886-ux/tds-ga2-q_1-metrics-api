import time
import uuid
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

app = FastAPI()

# --- Your Assigned Values ---
ALLOWED_ORIGIN = "https://dash-vfhtis.example.com"
MY_EMAIL = "24f2004886@ds.study.iitm.ac.in"
EXAM_ORIGIN = "https://exam.sanand.workers.dev"  # Allows the portal to run verification scripts

@app.middleware("http")
async def add_process_time_and_uuid(request: Request, call_next):
    start_time = time.perf_counter()

    # 1. Capture or generate unique tracking ticket
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))

    # Run the internal endpoint math
    response: Response = await call_next(request)

    # 2. Track exactly how long execution took
    process_time = time.perf_counter() - start_time

    # 3. Inject tracking headers into the outgoing package
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = f"{process_time:.6f}"

    # 4. Filter origins (Strict CORS block)
    origin = request.headers.get("origin")
    if origin in [ALLOWED_ORIGIN, EXAM_ORIGIN]:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Headers"] = "X-Request-ID, Content-Type"
        response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"

    return response

# Handle CORS handshake preflight
@app.options("/stats")
async def preflight_handler(request: Request):
    origin = request.headers.get("origin")
    if origin in [ALLOWED_ORIGIN, EXAM_ORIGIN]:
        return Response(
            status_code=200,
            headers={
                "Access-Control-Allow-Origin": origin,
                "Access-Control-Allow-Headers": "X-Request-ID, Content-Type",
                "Access-Control-Allow-Methods": "GET, OPTIONS",
            }
        )
    return Response(status_code=400)

@app.get("/stats")
async def get_stats(values: str = None):
    if not values:
        return JSONResponse(status_code=422, content={"detail": "Missing values"})

    try:
        # Split string by commas, clean spaces, convert text to numbers
        nums = [int(x.strip()) for x in values.split(",") if x.strip()]

        count_n = len(nums)
        sum_s = sum(nums)

        return {
            "email": MY_EMAIL,
            "count": count_n,
            "sum": sum_s,
            "min": min(nums),
            "max": max(nums),
            "mean": round(sum_s / count_n, 4)
        }
    except Exception:
        return JSONResponse(status_code=422, content={"detail": "Invalid numbers format"})
