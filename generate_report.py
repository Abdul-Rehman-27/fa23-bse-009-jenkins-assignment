"""Convert the pytest JUnit XML file into a JSON report with real test results."""
import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

junit_path = sys.argv[1] if len(sys.argv) > 1 else "reports/junit.xml"
out_path = sys.argv[2] if len(sys.argv) > 2 else "reports/report.json"

tests, passed, failed, skipped = [], 0, 0, 0
root = ET.parse(junit_path).getroot()
for case in root.iter("testcase"):
    if case.find("failure") is not None or case.find("error") is not None:
        status = "failed"; failed += 1
    elif case.find("skipped") is not None:
        status = "skipped"; skipped += 1
    else:
        status = "passed"; passed += 1
    tests.append({"name": case.get("name"), "status": status})

report = {
    "job_name": os.environ.get("JOB_NAME", "local"),
    "build_number": os.environ.get("BUILD_NUMBER", "0"),
    "agent_name": os.environ.get("NODE_NAME", "local"),
    "git_commit": os.environ.get("GIT_COMMIT", "unknown"),
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "total_tests": passed + failed + skipped,
    "passed": passed,
    "failed": failed,
    "skipped": skipped,
    "overall_result": "SUCCESS" if failed == 0 else "FAILURE",
    "tests": tests,
}
os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print(json.dumps(report, indent=2))
