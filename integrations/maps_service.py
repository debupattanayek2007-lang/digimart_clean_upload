class MapsService:
    """Serviceability & distance estimation helper for delivery assignment."""

    @staticmethod
    def estimate_delivery_distance_km(pickup_pin: str, drop_pin: str) -> float:
        if not pickup_pin or not drop_pin:
            return 5.0
        if str(pickup_pin).strip() == str(drop_pin).strip():
            return 2.5
        if str(pickup_pin)[:3] == str(drop_pin)[:3]:
            return 6.8
        return 14.5

    @staticmethod
    def calculate_dynamic_delivery_fee(base_fee: float, pickup_pin: str, drop_pin: str) -> float:
        km = MapsService.estimate_delivery_distance_km(pickup_pin, drop_pin)
        if km <= 3.0:
            return round(base_fee, 2)
        extra = (km - 3.0) * 4.0
        return round(base_fee + extra, 2)
