"""Lab 3 - create five courses, enroll one student in all of them, and time the schedule request.

Usage: python setup_and_time.py
"""
import time

import httpx

COURSES = "http://localhost:8001"
ENROLL = "http://localhost:8002"
STUDENT = "120201234"
codes = ["BSWE4321", "BSWE4123", "BSWE3311", "BSWE3420", "BSWE2210"]

with httpx.Client(timeout=30.0) as client:
    for code in codes:
        course = {"code": code, "title": f"Course {code}", "credits": 3, "capacity": 30}
        client.put(f"{COURSES}/courses/{code}", json=course)  # idempotent: safe to rerun
        r = client.post(f"{ENROLL}/enrollments", json={"student_id": STUDENT, "course_code": code})
        print(f"enroll in {code}: {r.status_code}")

    start = time.perf_counter()
    r = client.get(f"{ENROLL}/students/{STUDENT}/schedule")
    seconds = time.perf_counter() - start
    print(f"\nschedule: status {r.status_code}, {len(r.json().get('courses', []))} courses, "
          f"took {seconds:.2f} s")
