from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.permissions import ROLE_PERMISSIONS
from app.core.permissions import Permission as PermissionName
from app.modules.users.models import Permission, Role


def seed_roles(session: Session) -> None:
    """Make the database match app/core/permissions.py. Safe to run repeatedly."""
    permissions = {p.name: p for p in session.scalars(select(Permission))}
    for name in PermissionName:
        if name not in permissions:
            permissions[name] = Permission(name=name.value)
            session.add(permissions[name])

    roles = {r.name: r for r in session.scalars(select(Role))}
    for role_name, granted in ROLE_PERMISSIONS.items():
        role = roles.get(role_name)
        if role is None:
            role = Role(name=role_name.value)
            session.add(role)
        role.permissions = [permissions[name] for name in sorted(granted)]
    session.commit()
