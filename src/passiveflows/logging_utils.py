from datetime import datetime, timezone
import subprocess
import uuid


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def make_run_id() -> str:
    return f"run_{uuid.uuid4().hex[:10]}"


def git_commit_short() -> str | None:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return None
