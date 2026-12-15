import httpx
from fastapi import HTTPException

from ..config import JUDGE0_API_KEY, JUDGE0_URL

LANGUAGE_IDS = {"python": 71, "c": 50, "cpp": 54, "java": 62}


async def execute(language: str, source_code: str, stdin: str = "") -> dict:
    if not JUDGE0_URL:
        raise HTTPException(status_code=503, detail="Code execution is not configured. Set JUDGE0_URL to enable the isolated Judge0 runner.")
    if language not in LANGUAGE_IDS:
        raise HTTPException(status_code=422, detail="Choose Python, C, C++, or Java.")
    headers = {"Content-Type": "application/json"}
    if JUDGE0_API_KEY:
        headers["X-Auth-Token"] = JUDGE0_API_KEY
    payload = {"source_code": source_code, "language_id": LANGUAGE_IDS[language], "stdin": stdin, "cpu_time_limit": 3, "memory_limit": 128000}
    try:
        async with httpx.AsyncClient(timeout=12) as client:
            response = await client.post(f"{JUDGE0_URL}/submissions?base64_encoded=false&wait=true", json=payload, headers=headers)
            response.raise_for_status()
            result = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="The configured code execution service did not return a usable result.") from exc
    state = result.get("status", {}).get("description", "Unknown")
    status = {"Accepted": "accepted", "Compilation Error": "compile_error", "Time Limit Exceeded": "timeout", "Runtime Error (NZEC)": "runtime_error"}.get(state, "wrong_answer" if state == "Wrong Answer" else "error")
    runtime = result.get("time_ms")
    if runtime is None and result.get("time") is not None:
        try:
            runtime = round(float(result["time"]) * 1000)
        except (TypeError, ValueError):
            runtime = None
    return {"status": status, "stdout": result.get("stdout") or "", "stderr": result.get("stderr") or result.get("compile_output") or "", "execution_ms": runtime, "passed": status == "accepted", "provider_status": state}

