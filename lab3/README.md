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

- Which request is rejected because the course is full? The second student's request for `LAB3A`. Its capacity is 1, so the first enrollment fills it, and the answer is 409 Conflict.
- List every HTTP request for one enrollment, from the browser to the Courses Service and back: The browser sends `POST /enrollments` to the Enrollment Service. The Enrollment Service sends `GET /courses/{code}` to the Courses Service, which answers with the course data (200 OK). After checking the capacity, the Enrollment Service answers the browser with 201 Created, or with 409 if the course is full.

## Experiment 2: Configuration and an unavailable service (expected results)

- Expected answer of the Enrollment Service with a wrong address and with the Courses Service stopped, and is it still running? In both cases the enrollment request returns 503 Service Unavailable, because the connection fails. The Enrollment Service keeps running, and its `/config` endpoint still answers.
- Why is 503 a better answer for the client than a crash or a 500 error? 503 tells the client that a service it depends on is temporarily unavailable. The Enrollment Service stays running and returns a clear response instead of crashing. A 500 is more general and does not explain the unavailable dependency.

## Experiment 3: A slow service, and threads to the rescue

I did not run this experiment. The times below are what I expect with five courses and `COURSES_DELAY=0.5`.

| Version of the schedule | COURSES_DELAY | Time measured (s) | Time you expected (s) |
|---|---:|---:|---:|
| One call after another | 0.5 | not measured | about 2.5 (5 calls x 0.5 s) |
| Parallel (threads) | 0.5 | not measured | about 0.5 (the 5 waits overlap) |

- Explain the two times. Why did the threads help so much here? One after another, each call waits about half a second, so five calls take about 2.5 seconds. With threads, the five calls wait at the same time, so the total is close to the delay of one call, about 0.5 seconds.
- Would threads help the same way if each call spent its time computing instead of waiting? Why? Not usually. Threads help here because the program is waiting for HTTP answers. For CPU-heavy work, Python threads do not give the same speed-up because of the Global Interpreter Lock (GIL) in normal CPython.

## Experiment 4: How long should a client wait?

I did not run this experiment. Expected results for one enrollment (`POST /enrollments`) with `COURSES_DELAY=3`:

| COURSES_DELAY | COURSES_TIMEOUT | Expected status code | Expected waiting time (s) |
|---:|---:|---:|---:|
| 3 | 1 | 504 | about 1 |
| 3 | 5 | 201 | about 3 |

- Which timeout is better for a student on registration day, and which for a background job that prints transcripts at night? A short timeout is better for a student during registration, because the student gets an answer quickly instead of waiting too long. A longer timeout is better for a background job at night, because it can wait for a slow service and finish instead of giving up early. The trade-off is speed against giving the service more time to answer.

## Challenge: Keep the schedule useful when a service fails

The code is implemented in `enrollment_service.py` (`load_course` and `schedule`). Expected result of `GET /students/{id}/schedule` after enrolling a student and stopping the Courses Service (not a real run):

```json
{
  "student_id": "120201234",
  "partial": true,
  "courses": [
    {
      "code": "BSWE4321",
      "available": false,
      "error_code": 503
    }
  ]
}
```

The schedule endpoint still answers 200 and keeps the course code. It marks the schedule as partial and shows error code 503.

## How to run

```bash
uvicorn courses_service:app --port 8001
uvicorn enrollment_service:app --port 8002
python setup_and_time.py
```
