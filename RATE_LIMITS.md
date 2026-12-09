# Rate limits (Unit 2 Lesson 9)

Flask-Limiter with memory storage, counted per client IP address.

| Endpoint | Limit | What it protects | What it costs |
|---|---|---|---|
| POST /login | 10 per minute | Password guessing: without a limit, a script can try thousands of passwords a minute against one account. | A real user who mistypes ten times in a minute waits until the minute resets. |
| POST /register | 10 per minute | Account spam: a script creating accounts in bulk. | Many people registering from one shared IP address (an office, a classroom) can hit it. |

Not limited: the recipe reads (GET /recipes, GET /recipes/<id>, GET /recipes/stats)
and the recipe writes. Reading is the API's normal job, a repeated read guesses
nothing, and writes already need a valid token; a limit there would slow real
users without protecting anything.

## Reproduce the 429

```
for i in $(seq 1 11); do
  curl -s -o /dev/null -w "%{http_code}\n" -X POST http://127.0.0.1:5000/login \
       -H "Content-Type: application/json" -d '{"username": "alice", "password": "wrong-password"}'
done
curl -i -X POST http://127.0.0.1:5000/login -H "Content-Type: application/json" -d '{"username": "alice", "password": "wrong-password"}'
```

The first ten answer 401; the eleventh and later answer 429 with
X-RateLimit-Limit, X-RateLimit-Remaining, X-RateLimit-Reset and Retry-After headers.
Memory storage resets when the app restarts.
