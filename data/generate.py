import csv
import random
import uuid
import os
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()
random.seed(42)

CATEGORIES = ["Electronics", "Books", "Clothing", "Home & Kitchen", "Sports", "Beauty", "Toys"]

POSITIVE_PHRASES = [
    "Absolutely love this product!", "Works perfectly, highly recommend.",
    "Exceeded my expectations.", "Great quality for the price.",
    "Fast shipping and excellent product.", "Best purchase I've made this year.",
    "Fantastic build quality.", "Very happy with this item.",
]
NEUTRAL_PHRASES = [
    "It's okay, does what it says.", "Average product, nothing special.",
    "Decent quality, expected better.", "Works as described.",
    "Not bad but not great either.", "Meets basic requirements.",
]
NEGATIVE_PHRASES = [
    "Very disappointed with this.", "Broke after one week of use.",
    "Complete waste of money.", "Does not work as advertised.",
    "Terrible quality, avoid this.", "Would not recommend to anyone.",
    "Returned immediately, very poor.", "Nothing like the description.",
]

def random_review_text(rating):
    if rating >= 4:
        base = random.choice(POSITIVE_PHRASES)
    elif rating == 3:
        base = random.choice(NEUTRAL_PHRASES)
    else:
        base = random.choice(NEGATIVE_PHRASES)
    return f"{base} {fake.sentence()} {fake.sentence()}"

def generate_data(num_products=1000, num_reviews=500_000):
    os.makedirs("data", exist_ok=True)

    print(f"Generating {num_products} products...")
    products = []
    for _ in range(num_products):
        products.append({
            "product_id": str(uuid.uuid4())[:12],
            "name": fake.catch_phrase(),
            "category": random.choice(CATEGORIES),
        })

    with open("data/products.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["product_id", "name", "category"])
        writer.writeheader()
        writer.writerows(products)

    print(f"Generating {num_reviews:,} reviews...")
    product_ids = [p["product_id"] for p in products]

    with open("data/reviews.csv", "w", newline="") as f:
        fieldnames = ["review_id", "product_id", "reviewer_name", "review_text", "rating", "source", "created_at"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        batch_size = 10_000
        for i in range(0, num_reviews, batch_size):
            batch = []
            for _ in range(min(batch_size, num_reviews - i)):
                rating = random.choices([1, 2, 3, 4, 5], weights=[10, 10, 20, 30, 30])[0]
                created = datetime.now() - timedelta(days=random.randint(0, 730))
                batch.append({
                    "review_id": str(uuid.uuid4()),
                    "product_id": random.choice(product_ids),
                    "reviewer_name": fake.name(),
                    "review_text": random_review_text(rating),
                    "rating": rating,
                    "source": random.choice(["web", "mobile", "api"]),
                    "created_at": created.isoformat(),
                })
            writer.writerows(batch)
            if (i + batch_size) % 100_000 == 0:
                print(f"  {i + batch_size:,} reviews written...")

    print("Done. Files saved to data/products.csv and data/reviews.csv")

if __name__ == "__main__":
    generate_data()
