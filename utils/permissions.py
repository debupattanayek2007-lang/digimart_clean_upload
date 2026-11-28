from models.user import User


def can_access_seller_panel(user: User) -> bool:
    return bool(user and user.is_authenticated and not user.is_blocked and user.is_approved_seller)


def can_access_delivery_panel(user: User) -> bool:
    return bool(user and user.is_authenticated and not user.is_blocked and user.is_approved_delivery)


def can_access_admin_panel(user: User) -> bool:
    return bool(user and user.is_authenticated and not user.is_blocked and user.is_admin)
