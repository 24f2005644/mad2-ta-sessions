# Live Doubt Board — SSE with Redis

```
doubt_board/
├── app.py
├── templates/index.html
└── static/script.js
```

## Run
```bash
# Terminal 1
redis-server

# Terminal 2
pip install flask flask-sse redis
python app.py
```
Open http://127.0.0.1:5000 in two or more tabs. Ask a doubt in one tab and it appears in every tab instantly.

## Must match
| app.py | script.js |
|---|---|
| `url_prefix="/stream"` | `new EventSource("/stream")` |
| `/ask_doubt` route | `fetch('/ask_doubt', ...)` |
| `type='doubt'` | `addEventListener('doubt', ...)` |
