# Lab 3: Two Services Talking over HTTP

Name: محمد سهيل أبوعودة  
Student number: 120211634

> **Note:** I did not have a computer to run the two services, so I could not run the experiments. The status codes, times and JSON below are the results I **expect** from reading the code, not measurements. The code files in this folder are the complete solution.

## Phase 1: Read the code (answer in my own words)

1. Where does the service get the address of the Courses Service, and what happens if the variable is not set?
   - Answer: It reads the address from the `COURSES_URL` environment variable. If I do not set it, the code uses `http://localhost:8001` as the default address.

2. Which line makes the Enrollment Service a client of another service?
   - Answer: This line does it: `courses_api = httpx.Client(base_url=COURSES_URL, timeout=TIMEOUT)`. It creates an HTTP client that the Enrollment Service uses to send requests to the Courses Service.

3. What does `fetch_course` return to the caller when the Courses Service is down, and when it is too slow?
   - Answer: It does not return course data in these cases. If the connection fails, it raises HTTP 503, and if the request takes longer than the timeout, it raises HTTP 504. The function handles both errors and gives a clear message.

4. Why is it better to create `courses_api` once, at the top, than inside every function?
   - Answer: Because I can reuse the same client for all requests instead of creating a new one every time. This keeps the code cleaner and avoids repeatedly creating HTTP client connections.

## Experiment 1: Two services working together (expected results)

Planned test: two courses, `LAB3A` with capacity 1 and `LAB3B` with capacity 3, and two enrollment requests for each course.

| Step | Request | Expected status code |
|---|---|---:|
| Create `LAB3A` and `LAB3B` | PUT /courses/{code} | 200 for each course |
| First student enrolls in `LAB3A` | POST /enrollments | 201 |
| Second student tries to enroll in `LAB3A` | POST /enrollments | 409 |
| First student enrolls in `LAB3B` | POST /enrollments | 201 |
| Second student enrolls in `LAB3B` | POST /enrollments | 201 |
| Enroll in a course that does not exist | POST /enrollments | 404 |
| Get the schedule of one student | GET /students/{id}/schedule | 200 |

- Which r
