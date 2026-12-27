import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

SEED = 42
random.seed(SEED)

OUTPUT_PATH = Path("data_sample/tickets_synthetic.csv")

# 10 realistic (subject, message) pairs per category
TEMPLATES: dict[str, list[tuple[str, str]]] = {
    "billing": [
        ("Refund not received", "I returned my headphones two weeks ago and still have no refund."),
        ("Charged twice", "My card was charged two times for the same order."),
        ("Invoice copy needed", "Please send me a PDF invoice for my recent order."),
        ("Unexpected charge", "I see an extra fee on my monthly credit card statement."),
        ("Payment failed", "My debit card keeps getting declined at checkout."),
        ("Need GST invoice", "Can you update the billing address and resend the tax invoice?"),
        ("Refund amount wrong", "I only received a partial refund for the returned item."),
        ("Cancel subscription billing", "Please stop auto-renewal so I am not charged next month."),
        ("Overcharged for shipping", "I qualified for free shipping but was billed a delivery fee."),
        ("Update payment method", "I want to replace my expired card on my billing profile."),
    ],
    "account": [
        ("Cannot log in", "Password reset email never arrives in my inbox."),
        ("Change delivery address", "I moved and want to update the address on my account."),
        ("Delete my account", "Please permanently close my profile and remove my data."),
        ("Account locked", "My account was locked after too many login attempts."),
        ("Update email address", "I no longer have access to my old email and need to switch it."),
        ("Two-factor code missing", "The OTP SMS for two-factor login is not arriving."),
        ("Profile name typo", "Please help me correct the spelling of my name in my profile."),
        ("Suspicious login alert", "I got an email about a sign-in from a device I do not recognize."),
        ("Merge duplicate accounts", "I accidentally signed up twice with two different emails."),
        ("Session keeps expiring", "The website logs me out every few minutes on my laptop."),
    ],
    "shipping": [
        ("Delivery delayed", "My order was due on Monday and tracking has not updated."),
        ("Wrong item delivered", "I received a blue kettle instead of the red one I ordered."),
        ("Package never arrived", "Tracking says delivered yesterday but nothing is at my door."),
        ("Damaged box on arrival", "The courier left a crushed box and the product inside is cracked."),
        ("Missing item in parcel", "I ordered three shirts but only two were inside the package."),
        ("Change shipping address", "Can I redirect my parcel before it goes out for delivery?"),
        ("Courier did not call", "Delivery failed even though I was home all afternoon."),
        ("Return pickup missed", "The pickup agent did not show up for my scheduled return."),
        ("Tracking link broken", "The tracking number in my dispatch email shows an error."),
        ("Express shipping late", "I paid for next-day delivery and it has been four days."),
    ],
    "product": [
        ("Product feature question", "Does the smart bulb work with voice assistants?"),
        ("Size guide help", "Do these running shoes run true to size or should I size up?"),
        ("Compatibility check", "Will this USB-C charger work safely with a 65W laptop?"),
        ("Item out of stock", "When will the matte black water bottle be back in stock?"),
        ("Missing warranty card", "My box did not include the warranty card or manual."),
        ("Color looks different", "The jacket looks much darker than the photos on the product page."),
        ("Material details", "Is this backpack water-resistant enough for heavy rain?"),
        ("Battery life question", "How many hours does the wireless speaker last on one charge?"),
        ("Spare parts request", "Can I buy a replacement lid for this insulated mug?"),
        ("Wash care instructions", "Is this cotton hoodie safe to tumble dry on low heat?"),
    ],
    "technical": [
        ("App crashes at checkout", "The mobile app closes every time I press pay."),
        ("Website error 500", "I get an internal server error when opening my order history."),
        ("Search filter broken", "Applying the price filter on the website returns blank results."),
        ("Cannot upload photo", "The app freezes when I try to attach a picture for a return."),
        ("Slow page loading", "Cart and checkout pages take over 20 seconds to load."),
        ("Push notifications broken", "I stopped receiving order status notifications on Android."),
        ("Checkout button disabled", "The place order button stays greyed out even with a valid address."),
        ("Dark mode text bug", "White text is unreadable on the light popup inside the app."),
        ("App login loop", "After entering my password the app redirects back to the login screen."),
        ("Coupon box glitch", "Typing in the checkout form clears the page and resets my cart."),
    ],
    "promotions": [
        ("Discount code not working", "The promo code says invalid even though it expires next week."),
        ("Referral bonus missing", "My friend completed an order but I did not get my referral credit."),
        ("Flash sale price mismatch", "The banner advertised 30 percent off but cart shows full price."),
        ("Cashback not credited", "I ordered during the festival sale and cashback is still pending."),
        ("Welcome coupon expired", "My first-order coupon arrived today and already says expired."),
        ("Free gift not added", "My cart met the minimum spend but the free tote bag was not included."),
        ("Loyalty points missing", "Points from my last two orders were never added to my rewards."),
        ("Stacking promo codes", "Can I combine the birthday voucher with the weekend sale code?"),
        ("Newsletter discount link", "The signup email link for 10 percent off gives a 404 error."),
        ("Student discount verification", "My student ID was approved but the discount is not applying."),
    ],
}

STATUSES = ["open", "pending", "closed"]
PRIORITIES = ["low", "medium", "high"]
NAMES = [
    "Asha Rao", "Mark Chen", "Priya Nair", "Tom Becker", "Lena Fischer",
    "Omar Hassan", "Sara Kim", "Diego Ruiz", "Mei Lin", "Ravi Patel",
]

rows = []
start_date = date(2026, 11, 1)
ticket_num = 1

for category, pairs in TEMPLATES.items():
    for subject, message in pairs:
        rows.append({
            "ticket_id": f"S{ticket_num:03d}",
            "customer_name": random.choice(NAMES),
            "subject": subject,
            "message": message,
            "category": category,
            "status": random.choice(STATUSES),
            "priority": random.choice(PRIORITIES),
            "created_at": (start_date + timedelta(days=random.randint(0, 29))).isoformat(),
            "has_message": True,
        })
        ticket_num += 1

df = pd.DataFrame(rows).sample(frac=1, random_state=SEED).reset_index(drop=True)
df.to_csv(OUTPUT_PATH, index=False)
print(f"Saved {len(df)} tickets to {OUTPUT_PATH}")
print(df["category"].value_counts())