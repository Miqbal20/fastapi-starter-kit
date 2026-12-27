import uuid
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import Depends
from sqlalchemy.exc import IntegrityError

from app.core import security
from app.core.config import get_settings
from app.core.context import ClientInfo
from app.core.database import DbSession
from app.core.errors import ConflictError, TooManyRequestsError, UnauthorizedError
from app.core.permissions import RoleName
from app.modules.audit.service import AuditAction, record_audit
from app.modules.auth.models import RefreshToken
from app.modules.auth.repository import RefreshTokenRepository
from app.modules.auth.schemas import RegisterRequest, TokenPair
from app.modules.auth.throttle import Throttle
from app.modules.users.models import User
from app.modules.users.repository import UserRepository


class AuthService:
    def __init__(self, session: DbSession) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.tokens = RefreshTokenRepository(session)
        self.throttle = Throttle(session)
        self.settings = get_settings()

    def register(self, data: RegisterRequest, client: ClientInfo) -> User:
        self._throttle(f"register:{client.ip}", self.settings.REGISTER_MAX_ATTEMPTS_PER_IP, client)
        email = data.email.lower()
        if self.users.get_by_email(email) is not None:
            raise ConflictError("Email already registered")
        roles = list(self.users.get_roles({RoleName.CUSTOMER.value}))
        if not roles:
            raise RuntimeError("roles are not seeded: run `python -m app.cli seed`")

        user = User(email=email, password_hash=security.hash_password(data.password), roles=roles)
        self.users.add(user)
        try:
            self.session.flush()
        except IntegrityError as exc:
            self.session.rollback()
            raise ConflictError("Email already registered") from exc
        record_audit(self.session, AuditAction.REGISTER, client, user_id=user.id)
        self.session.commit()
        return user

    def login(self, email: str, password: str, client: ClientInfo) -> TokenPair:
        email = email.strip().lower()[:320]
        ip_key = f"login-ip:{client.ip}"
        account_key = f"login-account:{email}"
        # IP first: a blocked address must not be able to keep locking accounts.
        self._throttle(ip_key, self.settings.LOGIN_MAX_ATTEMPTS_PER_IP, client, email)
        self._throttle(account_key, self.settings.LOGIN_MAX_ATTEMPTS, client, email)

        user = self.users.get_by_email(email)
        valid = len(password) <= security.MAX_PASSWORD_LENGTH and security.verify_password(
            password, user.password_hash if user else None
        )
        if user is None or not valid or not user.is_active:
            record_audit(
                self.session,
                AuditAction.LOGIN_FAILED,
                client,
                user_id=user.id if user else None,
                detail={"email": email},
            )
            self.session.commit()
            raise UnauthorizedError("Incorrect email or password")

        self.throttle.clear(account_key)
        self.throttle.forgive(ip_key)
        record_audit(self.session, AuditAction.LOGIN_SUCCEEDED, client, user_id=user.id)
        pair = self._issue_tokens(user.id, uuid.uuid4().hex)
        self.session.commit()
        return pair

    def refresh(self, refresh_token: str, client: ClientInfo) -> TokenPair:
        stored = self.tokens.get_by_hash(security.hash_token(refresh_token))
        if stored is None:
            raise UnauthorizedError("Invalid refresh token")
        if stored.revoked_at is not None or not self.tokens.consume(stored.id):
            # A used token came back: assume theft and end the whole session.
            self.tokens.revoke_family(stored.family_id)
            record_audit(self.session, AuditAction.REFRESH_REUSED, client, user_id=stored.user_id)
            self.session.commit()
            raise UnauthorizedError("Invalid refresh token")

        expires_at = stored.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)
        user = self.users.get(stored.user_id)
        if expires_at <= datetime.now(UTC) or user is None or not user.is_active:
            self.session.commit()
            raise UnauthorizedError("Invalid refresh token")

        pair = self._issue_tokens(user.id, stored.family_id)
        self.session.commit()
        return pair

    def logout(self, refresh_token: str, client: ClientInfo) -> None:
        stored = self.tokens.get_by_hash(security.hash_token(refresh_token))
        if stored is None:
            return
        self.tokens.revoke_family(stored.family_id)
        record_audit(self.session, AuditAction.LOGOUT, client, user_id=stored.user_id)
        self.session.commit()

    def _issue_tokens(self, user_id: int, family_id: str) -> TokenPair:
        refresh_token = security.new_refresh_token()
        self.tokens.add(
            RefreshToken(
                user_id=user_id,
                token_hash=security.hash_token(refresh_token),
                family_id=family_id,
                expires_at=datetime.now(UTC) + timedelta(days=self.settings.REFRESH_TOKEN_DAYS),
            )
        )
        return TokenPair(
            access_token=security.create_access_token(user_id),
            refresh_token=refresh_token,
            expires_in=self.settings.ACCESS_TOKEN_MINUTES * 60,
        )

    def _throttle(
        self, key: str, max_attempts: int, client: ClientInfo, email: str | None = None
    ) -> None:
        wait = self.throttle.hit(key, max_attempts)
        if not wait:
            return
        record_audit(
            self.session,
            AuditAction.LOGIN_BLOCKED,
            client,
            detail={"email": email} if email else None,
        )
        self.session.commit()
        raise TooManyRequestsError("Too many attempts, try again later", retry_after=wait)


AuthServiceDep = Annotated[AuthService, Depends()]
