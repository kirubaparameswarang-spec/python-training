import os
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TEST_DIR = BASE_DIR / "tests"

env = os.environ.copy()
env["PYTHONPATH"] = str(BASE_DIR)

print("=" * 60)
print("TASK 3 - ENTERPRISE DATA AND SECURITY TESTS")
print("=" * 60)

# Run unittest-based access-control tests
access_result = subprocess.run(
    [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        str(TEST_DIR),
        "-p",
        "test_access_control.py",
        "-v",
    ],
    env=env,
)

# Run standalone SQL security tests
security_result = subprocess.run(
    [
        sys.executable,
        str(TEST_DIR / "test_security.py"),
    ],
    env=env,
)

print("\n" + "=" * 60)

if access_result.returncode == 0 and security_result.returncode == 0:
    print("ALL TASK 3 TESTS PASSED")
else:
    print("SOME TASK 3 TESTS FAILED")
    sys.exit(1)
