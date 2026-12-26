import asyncio
from typing import Any, Dict, Optional


class JobQueue:
    def __init__(self, max_retries: int = 3):
        self._jobs: Dict[int, Dict[str, Any]] = {}
        self._next_id = 1
        self.max_retries = max_retries

    def enqueue(self, payload: dict) -> int:
        job_id = self._next_id
        self._next_id += 1
        self._jobs[job_id] = {
            "id": job_id,
            "payload": payload,
            "status": "pending",
            "retries": 0,
            "result": None,
        }
        return job_id

    async def dequeue(self) -> Optional[Dict]:
        job = self._claim_next()
        if job is None:
            return None
        # Simulated dispatch latency. The job is already reserved at this
        # point, so the delay can no longer hand it to a second worker.
        await asyncio.sleep(0.01)
        return job

    def _claim_next(self) -> Optional[Dict[str, Any]]:
        """Reserve the oldest pending job, or return None if there is none.

        The read of ``status`` and the write of ``processing`` happen with no
        ``await`` between them, so the claim is atomic with respect to the
        event loop: no other worker can observe this job as pending.
        """
        for job in self._jobs.values():
            if job["status"] == "pending":
                job["status"] = "processing"
                return job
        return None

    def complete(self, job_id: int, result: Any) -> None:
        self._jobs[job_id]["status"] = "done"
        self._jobs[job_id]["result"] = result

    def fail(self, job_id: int, error: str) -> None:
        job = self._jobs[job_id]
        if job["retries"] < self.max_retries:
            job["retries"] += 1
            job["status"] = "pending"
        else:
            job["status"] = "failed"
            job["result"] = error

    @property
    def all_jobs(self) -> Dict[int, Dict]:
        return self._jobs
