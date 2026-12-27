from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.modules.auth.models import RefreshToken


class RefreshTokenRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, token: RefreshToken) -> None:
        self.session.add(token)

    def get_by_hash(self, token_hash: str) -> RefreshToken | None:
        return self.session.scalar(
            select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        )

    def consume(self, token_id: int) -> bool:
        """Revoke one token. False if a concurrent request got there first."""
        statement = (
            update(RefreshToken)
            .where(RefreshToken.id == token_id, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=datetime.now(UTC))
            .returning(RefreshToken.id)
        )
        return self.session.scalar(statement) is not None

    def revoke_family(self, family_id: str) -> None:
        self._revoke(RefreshToken.family_id == family_id)

    def revoke_user(self, user_id: int) -> None:
        self._revoke(RefreshToken.user_id == user_id)

    def _revoke(self, condition) -> None:
        self.session.execute(
            update(RefreshToken)
            .where(condition, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=datetime.now(UTC))
        )
