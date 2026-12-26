"""Record GitHub's real run and step data for a successful run of this fork."""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import requests

repo = "Yassiine20/xrwvm-fullstack_developer_capstone"
api = f"https://api.github.com/repos/{repo}"
headers = {"Accept": "application/vnd.github+json"}
if os.getenv("GH_TOKEN"):
    headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]


def get(path):
    response = requests.get(api + path, headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()


def record(run_id):
    path = f"/actions/runs/{run_id}"
    for _ in range(45):
        run = get(path)
        print(run["html_url"], run["status"], run["conclusion"], flush=True)
        if run["status"] == "completed":
            break
        time.sleep(20)
    jobs = get(path + "/jobs")["jobs"]
    for job in jobs:
        for step in job["steps"]:
            print(step["name"], step["conclusion"])
    if not (
        run["conclusion"] == "success"
        and run["head_branch"] == "main"
        and run["name"] == "Cars Dealership CI"
        and jobs
        and all(job["conclusion"] == "success" for job in jobs)
    ):
        raise SystemExit("No successful CI result. Evidence was not written.")
    out = Path("assessment_evidence")
    out.mkdir(exist_ok=True)
    report = {
        key: run[key]
        for key in [
            "html_url",
            "name",
            "head_branch",
            "head_sha",
            "status",
            "conclusion",
            "created_at",
            "updated_at",
        ]
    }
    report["jobs"] = [
        {key: job[key] for key in ["name", "html_url", "status", "conclusion", "steps"]}
        for job in jobs
    ]
    for job, summary in zip(jobs, report["jobs"]):
        check_id = int(job["check_run_url"].rsplit("/", 1)[-1])
        annotations = f"/check-runs/{check_id}/annotations"
        summary["annotations_url"] = api + annotations
        summary["output"] = [
            {key: item[key] for key in ("title", "message")}
            for item in get(annotations)
            if item["annotation_level"] == "notice"
            and item["title"]
            in {
                "Django and Flask",
                "Node and MongoDB",
                "React and static assets",
                "HTTP checks",
            }
        ]
    text = (
        f"GET {api}{path}\nGET {api}{path}/jobs\n" + json.dumps(report, indent=2) + "\n"
    )
    (out / "CICD").write_text(text)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        record(int(sys.argv[1]))
    else:
        sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        for _ in range(8):
            runs = get("/actions/workflows/ci.yml/runs?head_sha=" + sha)[
                "workflow_runs"
            ]
            if runs:
                record(runs[0]["id"])
                break
            time.sleep(8)
        else:
            raise SystemExit("No run found for this commit.")
