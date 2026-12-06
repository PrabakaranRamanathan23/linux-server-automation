

import shutil
import subprocess
import urllib.request
import urllib.error
from datetime import datetime, timezone
import sys
import argparse


# =============================================
# 1. Command-Line Configuration
# =============================================

parser = argparse.ArgumentParser(
    description="Linux Server Health Monitoring Tool"
)

parser.add_argument(
    "--url",
    default="http://127.0.0.1/health",
    help="HTTP health endpoint URL"
)

parser.add_argument(
    "--service",
    default="nginx",
    help="Systemd service to monitor"
)

parser.add_argument(
    "--warn",
    type=float,
    default=80,
    help="Disk warning threshold"
)

parser.add_argument(
    "--critical",
    type=float,
    default=90,
    help="Disk critical threshold"
)

args = parser.parse_args()

if not 0 <= args.warn < args.critical <= 100:
    parser.error(
        "Thresholds must satisfy "
        "0 <= warn < critical <= 100"
    )


# =============================================
# 2. Initialize Monitoring
# =============================================

timestamp = datetime.now(timezone.utc).isoformat()
results = []

print(f"Health Check Time: {timestamp}")
print("=" * 45)


# =============================================
# 3. Disk Health Check
# =============================================

print("\nDisk Health Check")

try:
    total, used, free = shutil.disk_usage("/")

    usage_percent = (used / total) * 100

    print(f"Disk usage: {usage_percent:.2f}%")
    print(f"Warning threshold: {args.warn}%")
    print(f"Critical threshold: {args.critical}%")

    if usage_percent >= args.critical:
        print("[FAIL] Critical disk usage")
        results.append("FAIL")

    elif usage_percent >= args.warn:
        print("[WARN] High disk usage")
        results.append("WARN")

    else:
        print("[PASS] Disk usage is normal")
        results.append("PASS")

except (OSError, ZeroDivisionError) as error:
    print(f"[FAIL] Disk check failed: {error}")
    results.append("FAIL")


# =============================================
# 4. Service Health Check
# =============================================

print("\nService Health Check")

try:
    result = subprocess.run(
        ["systemctl", "is-active", "--", args.service],
        capture_output=True,
        text=True,
        timeout=5
    )

    service_status = result.stdout.strip()

    print(f"Service: {args.service}")
    print(f"Service status: {service_status}")

    if service_status == "active" and result.returncode == 0:
        print(f"[PASS] {args.service} service is running")
        results.append("PASS")

    else:
        print(f"[FAIL] {args.service} service is not running")
        results.append("FAIL")

except (subprocess.TimeoutExpired, OSError) as error:
    print(f"[FAIL] Service check failed: {error}")
    results.append("FAIL")


# =============================================
# 5. HTTP Health Check
# =============================================

print("\nHTTP Health Check")

url = args.url

print(f"Target URL: {url}")

try:
    with urllib.request.urlopen(url, timeout=5) as response:

        status_code = response.status
        body = response.read(4096).decode().strip()

        print(f"HTTP status: {status_code}")
        print(f"Response body: {body}")

        if status_code == 200 and body == "OK":
            print("[PASS] HTTP endpoint is healthy")
            results.append("PASS")

        else:
            print("[FAIL] Unexpected HTTP response")
            results.append("FAIL")

except urllib.error.HTTPError as error:
    print(f"[FAIL] HTTP status: {error.code}")
    results.append("FAIL")

except (OSError, UnicodeError, ValueError) as error:
    print(f"[FAIL] HTTP check failed: {error}")
    results.append("FAIL")


# =============================================
# 6. Overall Health Status and Exit Codes
# =============================================

print("\n" + "=" * 45)

print(f"Passed checks: {results.count('PASS')}")
print(f"Warning checks: {results.count('WARN')}")
print(f"Failed checks: {results.count('FAIL')}")

if "FAIL" in results:
    print("Overall status: FAIL")
    sys.exit(2)

elif "WARN" in results:
    print("Overall status: WARN")
    sys.exit(1)

else:
    print("Overall status: PASS")
    sys.exit(0)
