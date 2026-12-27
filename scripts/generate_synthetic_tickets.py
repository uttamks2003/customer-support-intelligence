import csv
import random
from pathlib import Path

random.seed(42)  # same output on every run

OUT_PATH = Path("data_sample/training_tickets_synthetic.csv")
TRAIN_PER_CATEGORY = 60
TEST_PER_CATEGORY = 20

# Train and test phrasings are kept apart on purpose. The test pool is never
# used for training, so test scores measure generalisation to new wording.
TEMPLATES = {
    "billing": {
        "train": [
            "I was charged twice for order {n}",
            "my refund for order {n} has not arrived",
            "the invoice for order {n} shows the wrong amount",
            "please send a receipt for payment {n}",
            "there is an unexpected fee on my bill for order {n}",
            "hi, sorry to bother you, but my card was billed two times for order {n}",
            "money still not back on my card from return {n}",
            "why was I debited more than the total for order {n}",
        ],
        "test": [
            "got a double payment taken from my account, order {n}",
            "still waiting on my money back for the cancelled order {n}",
            "chrgd twice for ordr {n} pls help",
            "can you check the amount on invoice {n}, it looks higher than agreed",
        ],
    },
    "account": {
        "train": [
            "I cannot log in to my account",
            "my password reset email never arrives",
            "please update the address on my account for order {n}",
            "my account is locked after too many attempts",
            "I want to change the email linked to my profile",
            "the login page keeps rejecting my password",
            "how do I delete my profile and saved details",
            "two-factor code is not being sent to my phone",
        ],
        "test": [
            "unable to sign in since yesterday, it says invalid credentials",
            "can someone reset my username, I forgot which one I used",
            "my profile shows someone else's name, please fix",
            "i got logged out and cant get back in",
        ],
    },
    "shipping": {
        "train": [
            "my order {n} has not arrived yet",
            "tracking for order {n} has not updated for days",
            "the parcel for order {n} was delivered to the wrong house",
            "I need to change the delivery date for order {n}",
            "my package for order {n} arrived damaged",
            "the courier says delivered but nothing was at my door for order {n}",
            "when will order {n} be dispatched",
            "the driver left my box with a neighbour without asking",
        ],
        "test": [
            "where is my parcel, it was due last week, order {n}",
            "the box for {n} came crushed and the item is broken",
            "pls reroute delivery of {n} to my office",
            "order {n} has shown out for delivery for 3 days now",
        ],
    },
    "product": {
        "train": [
            "does the smart bulb work with voice assistants",
            "what is the battery life of the headphones",
            "is the kettle dishwasher safe",
            "what size is the medium jacket in centimetres",
            "does this laptop come with a charger",
            "is this camera waterproof",
            "which colours does the backpack come in",
            "does the blender have a warranty",
        ],
        "test": [
            "will the air fryer fit under a standard kitchen cabinet",
            "how long does the vacuum battery last on one charge",
            "is the speaker compatible with bluetooth 5",
            "what material is the yoga mat made from",
        ],
    },
    "technical": {
        "train": [
            "the app crashes when I press pay",
            "the website shows an error page at checkout",
            "the mobile app freezes on startup",
            "videos will not play in the app",
            "the page never finishes loading on my phone",
            "every time I open settings the screen goes white",
            "notifications stopped working after the last update",
            "the site times out when I add items to the cart",
        ],
        "test": [
            "app keeps force closing whenever i open the camera tab",
            "payment page gives a 500 error, cant finish buying",
            "search results do not load and the spinner just spins",
            "the update broke the login screen on my tablet",
        ],
    },
    "promotions": {
        "train": [
            "my discount code is not working",
            "the coupon from the newsletter has expired",
            "I was not given the promotional price shown in the advert",
            "can I combine two discount codes",
            "the sale price was not applied to my basket",
            "the voucher says valid but the checkout rejects it",
            "I signed up for the welcome offer but never got the code",
            "my student discount disappeared from my account",
        ],
        "test": [
            "promo code ignored at checkout even though its still in date",
            "is the black friday deal still on for my order",
            "where is the reward points bonus I was promised",
            "can you apply the loyalty discount to my past order {n}",
        ],
    },
}


def build_rows() -> list[dict]:
    rows = []
    for category, pools in TEMPLATES.items():
        for split, count in (("train", TRAIN_PER_CATEGORY), ("test", TEST_PER_CATEGORY)):
            for _ in range(count):
                template = random.choice(pools[split])
                rows.append({
                    "text": template.format(n=random.randint(1000, 9999)),
                    "category": category,
                    "split": split,
                    "is_synthetic": True,
                })
    random.shuffle(rows)
    for i, row in enumerate(rows, start=1):
        row["ticket_id"] = f"S{i:03d}"
    return rows


def main() -> None:
    rows = build_rows()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["ticket_id", "text", "category", "split", "is_synthetic"]
    with OUT_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic tickets to {OUT_PATH}")


if __name__ == "__main__":
    main()