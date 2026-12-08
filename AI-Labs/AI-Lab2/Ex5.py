import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
import json
from pydantic import BaseModel, Field
from typing import Optional


load_dotenv(Path(__file__).resolve().parent / ".env")
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"]
)
MODEL = "openrouter/free" 

class Review(BaseModel):
    hotel_name: str = Field(description="The name of the hotel")
    rating: int = Field(description="The rating of the hotel, between 1 and 5", ge=1, le=5)  # rating must be between 1 and 5
    nights: Optional[int] = None  # nights is optional
    positives: list[str] = Field(description="List of positive aspects of the stay")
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
print("Complaints: ", result.complaints)
print("Rating: ", result.rating)