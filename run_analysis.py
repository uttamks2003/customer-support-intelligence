from app.analysis import (
    category_counts,
    clean_tickets,
    daily_volume,
    load_raw,
    status_by_priority,
)

raw = load_raw()
print(f"Raw rows: {len(raw)}")
print(f"Missing messages: {raw['message'].isna().sum()}")
print(f"Invalid dates: {raw['created_at'].isna().sum()}\n")

clean = clean_tickets(raw)
print(f"Clean rows after de-duplication: {len(clean)}")
print(f"Tickets without a message: {(~clean['has_message']).sum()}\n")

print("Tickets per category:")
print(category_counts(clean), "\n")

print("Status by priority:")
print(status_by_priority(clean), "\n")

print("Daily ticket volume:")
print(daily_volume(clean))