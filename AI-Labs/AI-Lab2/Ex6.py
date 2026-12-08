import os, json
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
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
    rating: Optional[int] = Field(None, description="The rating of the hotel, between 1 and 5", ge=1, le=5)
    nights: Optional[int] = None
    positives: list[str] = Field(default_factory=list, description="List of positive aspects of the stay")
    complaints: list[str] = Field(default_factory=list, description="List of complaints")

# List of Hawaii hotel reviews
reviews = [
    "Stayed 3 nights at the Kailua Beach Inn. Room was spotless and staff were great, but parking cost $25 a night which felt like a ripoff. 4 stars.",
    "The Maui Paradise Resort was amazing! Loved the ocean view, friendly staff, and excellent breakfast. Best vacation ever! 5 stars.",
    "Ala Moana Hotel was okay. The room was clean but noisy. Location was convenient.",  # No rating
    "",  # Empty review
    "I really enjoyed my stay at the Royal Hawaiian. Great pool, comfortable bed, and reasonable prices. Only minor issue was slow WiFi. 4 stars.",
    "My flight to Hawaii was delayed and I missed my connection. The airport staff was unhelpful.",  # Off-topic review
    "Halekulani stayed in a beautiful oceanfront room for 2 nights. Expensive but worth it for the views and service. 5 stars.",
]

# Loop over reviews and extract with LLM
for i, review_text in enumerate(reviews, 1):
    print(f"\n--- Review {i} ---")
    print(f"Input: {review_text[:70]}..." if len(review_text) > 50 else f"Input: {review_text}")
    
    if not review_text.strip():
        print("Skipped: Empty review")
        continue
    
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{
            "role": "user", 
            "content": f"Extract the review details. Return only a JSON object with keys: hotel_name, rating (1-5 or null if not provided), nights (or null), positives list, and complaints list.\n\n{review_text}"
        }],
        response_format={"type": "json_object"},
        temperature=0
    )
    
    try:
        data = json.loads(response.choices[0].message.content)
        
        # Handle case where response is wrapped in a list
        #if isinstance(data, list):
        #    data = data[0]
        
        result = Review.model_validate(data)
        print(f"Hotel: {result.hotel_name}")
        print(f"Rating: {result.rating}")
        print(f"Nights: {result.nights}")
        print(f"Positives: {result.positives}")
        print(f"Complaints: {result.complaints}")
    except Exception as e:
        print(f"Error parsing review: {e}")
