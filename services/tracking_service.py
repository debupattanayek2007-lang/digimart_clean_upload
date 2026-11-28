from models.order import Order
from utils.constants import ORDER_STATUS_PIPELINE


class TrackingService:
    @staticmethod
    def get_order_timeline(order: Order) -> list:
        if order.order_status == "Cancelled":
            return [{"step": "Order Cancelled", "completed": True, "current": True}]

        try:
            current_idx = ORDER_STATUS_PIPELINE.index(order.order_status)
        except ValueError:
            current_idx = 0

        timeline = []
        for idx, step_name in enumerate(ORDER_STATUS_PIPELINE):
            timeline.append(
                {
                    "step": step_name,
                    "completed": idx <= current_idx,
                    "current": idx == current_idx,
                }
            )
        return timeline
