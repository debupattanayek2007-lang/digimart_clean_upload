ROLE_TYPES = ("customer", "seller", "delivery", "admin")

ORDER_STATUS_PIPELINE = [
    "Order Placed",
    "Seller Notified",
    "Order Accepted",
    "Preparing Order",
    "Ready for Pickup",
    "Delivery Partner Assigned",
    "Picked Up",
    "Out for Delivery",
    "Delivered",
]

CANCELLABLE_STATUSES = {
    "Order Placed",
    "Seller Notified",
    "Order Accepted",
    "Preparing Order",
}

PAYMENT_METHODS = [
    ("COD", "Simulated Cash on Delivery (Demo Test — ₹0 Real Money)"),
    ("Direct_UPI", "Simulated UPI / PhonePe Test (Demo Only — Do Not Send Real Money)"),
]

VEHICLE_TYPES = [
    "Bicycle / E-Cycle",
    "Motorbike / Scooter",
    "Three-Wheeler Auto",
    "Mini Van / Pickup",
]
