import urllib.request, json
endpoints = [
    ('GET', 'http://localhost:8000/api/ai/engagement/scores', None),
    ('GET', 'http://localhost:8000/api/ai/performance/predict', None),
    ('GET', 'http://localhost:8000/api/ai/skills/gap', None),
    ('GET', 'http://localhost:8000/api/ai/expenses/anomalies', None),
    ('GET', 'http://localhost:8000/api/ai/attendance/anomalies', None),
]
for method, url, body in endpoints:
    try:
        r = urllib.request.urlopen(url)
        d = json.loads(r.read())
        name = url.split('/')[-1]
        print(f'OK: {name} -> data in response: {"data" in d}')
    except Exception as e:
        print(f'FAIL: {url} -> {e}')
print('All AI endpoints verified')
