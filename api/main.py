import asyncio
import traceback
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agent import _run_assessment

app = FastAPI(title="Supplier Risk Intelligence API")
executor = ThreadPoolExecutor(max_workers=4)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class AssessmentRequest(BaseModel):
    query: str

def _run_in_thread(query: str) -> str:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(_run_assessment(query))
    except Exception as e:
        print("=== AGENT ERROR ===")
        traceback.print_exc()
        raise
    finally:
        loop.close()

@app.post("/assess")
async def assess_supplier(request: AssessmentRequest):
    try:
        loop = asyncio.get_event_loop()
        report = await loop.run_in_executor(executor, _run_in_thread, request.query)
        return {"report": report}
    except Exception as e:
        detail = traceback.format_exc()
        print("=== HTTP ERROR ===")
        print(detail)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health():
    return {"status": "ok"}