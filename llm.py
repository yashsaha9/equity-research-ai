from google import genai

MODEL = "gemini-3.5-flash-lite"  # replace with a Flash model listed as free in AI Studio


def ask(prompt, api_key):
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(model=MODEL, contents=prompt)
    return response.text