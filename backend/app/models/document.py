from sqlalchemy import ForeignKey, Integer, LargeBinary, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class UserDocument(TimestampMixin, Base):
    """A file a user chose to upload (marksheet, certificate...). One per type per user.

    The bytes live in the database for this prototype (deferred, so lists never
    load them). A larger system would move them to object storage.
    """

    __tablename__ = "user_documents"
    __table_args__ = (UniqueConstraint("user_id", "doc_type", name="uq_userdoc_user_type"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    doc_type: Mapped[str] = mapped_column(String(40))
    filename: Mapped[str] = mapped_column(String(200))
    content_type: Mapped[str] = mapped_column(String(40))
    size_bytes: Mapped[int] = mapped_column(Integer)
    data: Mapped[bytes] = mapped_column(LargeBinary, deferred=True)
