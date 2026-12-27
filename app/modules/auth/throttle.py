"""Attempt counting and temporary lockout, stored in the database so all workers share it."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, or_, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.modules.auth.models import LoginAttempt


def _as_utc(value: datetime) -> datetime:
    # SQLite returns naive datetimes; everything here is stored as UTC.
    return value if value.tzinfo else value.replace(tzinfo=UTC)


class Throttle:
    def __init__(self, session: Session) -> None:
        self.session = session

    def hit(self, key: str, max_attempts: int) -> int:
        """Count one attempt and return seconds to wait (0 = allowed). Commits.

        The attempt is counted before the password is checked, so parallel
        requests cannot all slip in under the limit.
        """
        settings = get_settings()
        now = datetime.now(UTC)
        self._reset_if_expired(key, now, timedelta(minutes=settings.LOGIN_WINDOW_MINUTES))

        row = self._increment(key)
        if row is None:
            try:
                self.session.add(LoginAttempt(key=key, attempts=1, window_started_at=now))
                self.session.commit()
                return 0
            except IntegrityError:
                self.session.rollback()
                row = self._increment(key)
        assert row is not None
        attempts, locked_until = row

        wait = 0
        if locked_until is not None:
            wait = int((_as_utc(locked_until) - now).total_seconds()) + 1
        elif attempts > max_attempts:
            lock = timedelta(minutes=settings.LOGIN_LOCK_MINUTES)
            self.session.execute(
                update(LoginAttempt).where(LoginAttempt.key == key).values(locked_until=now + lock)
            )
            wait = int(lock.total_seconds())
        self.session.commit()
        return wait

    def clear(self, key: str) -> None:
        self.session.execute(delete(LoginAttempt).where(LoginAttempt.key == key))

    def forgive(self, key: str) -> None:
        """Take back one attempt that turned out to be legitimate."""
        self.session.execute(
            update(LoginAttempt)
            .where(LoginAttempt.key == key, LoginAttempt.attempts > 0)
            .values(attempts=LoginAttempt.attempts - 1)
        )

    def _reset_if_expired(self, key: str, now: datetime, window: timedelta) -> None:
        self.session.execute(
            delete(LoginAttempt).where(
                LoginAttempt.key == key,
                or_(
                    LoginAttempt.locked_until <= now,
                    LoginAttempt.locked_until.is_(None)
                    & (LoginAttempt.window_started_at <= now - window),
                ),
            )
        )

    def _increment(self, key: str) -> tuple[int, datetime | None] | None:
        statement = (
            update(LoginAttempt)
            .where(LoginAttempt.key == key)
            .values(attempts=LoginAttempt.attempts + 1)
            .returning(LoginAttempt.attempts, LoginAttempt.locked_until)
        )
        row = self.session.execute(statement).first()
        return None if row is None else (row[0], row[1])
