"""Management commands: `python -m app.cli seed` and `python -m app.cli create-admin EMAIL`."""

import argparse
import getpass
import os
import sys

from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.permissions import RoleName
from app.core.security import MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH, hash_password
from app.modules import models  # noqa: F401
from app.modules.users.models import User
from app.modules.users.repository import UserRepository
from app.modules.users.seed import seed_roles


def create_admin(session: Session, email: str) -> str:
    try:
        email = TypeAdapter(EmailStr).validate_python(email).lower()
    except ValidationError:
        sys.exit("Invalid email address")
    seed_roles(session)
    users = UserRepository(session)
    [admin] = users.get_roles({RoleName.ADMIN.value})

    user = users.get_by_email(email)
    if user is not None:
        if admin not in user.roles:
            user.roles.append(admin)
        session.commit()
        return "Admin role granted to the existing user (password unchanged)."

    # Never a command-line argument: those end up in shell history.
    password = os.environ.get("ADMIN_PASSWORD") or getpass.getpass("Password: ")
    if not MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH:
        sys.exit(f"Password must be {MIN_PASSWORD_LENGTH}-{MAX_PASSWORD_LENGTH} characters")
    users.add(User(email=email, password_hash=hash_password(password), roles=[admin]))
    session.commit()
    return "Admin user created."


def main() -> None:
    parser = argparse.ArgumentParser(prog="app.cli")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("seed", help="create or update roles and permissions")
    commands.add_parser("create-admin").add_argument("email")
    args = parser.parse_args()

    with SessionLocal() as session:
        if args.command == "seed":
            seed_roles(session)
            print("Roles and permissions are up to date.")
        else:
            print(create_admin(session, args.email))


if __name__ == "__main__":
    main()
