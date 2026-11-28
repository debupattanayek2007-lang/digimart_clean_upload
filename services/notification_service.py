from database.db import db
from models.notification import Notification


class NotificationService:
    @staticmethod
    def notify(user_id: int, title: str, message: str, link_url: str = None) -> None:
        db.session.add(
            Notification(
                user_id=user_id,
                title=title,
                message=message,
                link_url=link_url,
            )
        )
        db.session.commit()

    @staticmethod
    def mark_all_read(user_id: int) -> None:
        Notification.query.filter_by(user_id=user_id, is_read=False).update({"is_read": True})
        db.session.commit()
