import asyncio
import uuid
import os
import json
from worker import run_task

tasks = {}

def create_task(session_id, group_url, task_type, payload, proxy=None):
    task_id = str(uuid.uuid4())[:8]
    stop_event = asyncio.Event()

    os.makedirs("sessions", exist_ok=True)
    session_file = f"sessions/{session_id}.json"
    if not os.path.exists(session_file):
        storage = {
            "cookies": [{
                "name": "sessionid",
                "value": session_id,
                "domain": ".instagram.com",
                "path": "/",
                "expires": -1,
                "httpOnly": True,
                "secure": True,
                "sameSite": "Lax"
            }],
            "origins": []
        }
        with open(session_file, "w") as f:
            json.dump(storage, f)

    tasks[task_id] = {
        "status": "running",
        "stop_event": stop_event,
        "group_url": group_url,
        "task_type": task_type,
        "payload": payload,
        "session_file": session_file
    }

    asyncio.create_task(_run(task_id, session_file, group_url, task_type, payload, stop_event, proxy))
    return task_id

async def _run(task_id, session_file, group_url, task_type, payload, stop_event, proxy):
    try:
        await run_task(task_id, session_file, group_url, task_type, payload, stop_event, proxy)
        tasks[task_id]["status"] = "completed"
    except Exception as e:
        tasks[task_id]["status"] = f"error: {e}"

def stop_task(task_id):
    if task_id in tasks:
        tasks[task_id]["stop_event"].set()
        tasks[task_id]["status"] = "stopping"
