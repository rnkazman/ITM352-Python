from pydantic import BaseModel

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

print(Review.model_dump_json(indent=4))