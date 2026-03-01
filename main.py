import os
from google import genai

# Initialize Gemini client
api_key = "AIzaSyBlpPHVPt9yyE2rh1EYUWTFymosKQdqbVw"
client = genai.Client(api_key=api_key)

# Read notes
with open("sample_notes.txt", "r", encoding="utf-8") as f:
    notes = f.read()

# Read prompt
with open("prompt.txt", "r", encoding="utf-8") as f:
    prompt = f.read()

full_input = prompt + "\n\nClass Notes:\n" + notes

# Generate content
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=full_input,
)

print(response.text)