from pydantic import BaseModel
import os, json
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent / ".env")
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"]
)
MODEL = "openrouter/free" 

class Review(BaseModel):
    hotel_name: str
    rating: int 
    nights: int
    positives: list[str]
    complaints: list[str]

Review = Review(
    hotel_name="Kailua Beach Inn",
    rating=4,
    nights=3,
    positives=["Room was spotless", "Staff were great"],
    complaints=["Parking cost $25 a night"]
)

response = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": f"Extract the review details.\n\n{Review}"}],
    response_format={"type": "json_object", "schema": Review.model_json_schema()},
    temperature=0
)

result = Review.model_validate_json(response.choices[0].message.content)
print(result.rating + 1)   # it's a real int now
print(result.complaints)
