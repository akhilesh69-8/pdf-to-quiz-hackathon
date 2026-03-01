import requests

url = "http://localhost:8000/api/generate"
with open('sample_notes.txt', 'rb') as f:
    files = {'file': f}
    response = requests.post(url, files=files)

print("Status Code:", response.status_code)
print("Response Length:", len(str(response.json())))
