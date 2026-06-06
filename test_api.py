import requests

try:
    print("Testing GET /documents...")
    res = requests.get('http://localhost:8000/api/v1/documents')
    print("Status:", res.status_code)
    print("Response:", res.text)
except Exception as e:
    print("GET error:", e)

try:
    print("\nTesting POST /upload...")
    files = {'file': ('test.txt', b'this is a test text for rag')}
    res = requests.post('http://localhost:8000/api/v1/upload', files=files)
    print("Status:", res.status_code)
    print("Response:", res.text)
except Exception as e:
    print("POST /upload error:", e)

try:
    print("\nTesting POST /query...")
    data = {'query': 'test query', 'top_k': 5}
    res = requests.post('http://localhost:8000/api/v1/query', json=data)
    print("Status:", res.status_code)
    print("Response:", res.text)
except Exception as e:
    print("POST /query error:", e)
