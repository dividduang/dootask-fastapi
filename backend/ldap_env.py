"""Bootstrap the LDAP group (thirdAccessSetting) from the deployment .env file.

The historical PHP deployment configured the directory in .env with the
variables LDAP_SERVER, LDAP_Bind_DN, LDAP_Bind_DN_PASSWORD and LDAP_Base_DN.
The FastAPI backend keeps the same configuration in the settings table, so the
file is translated once at startup instead of being typed into the admin page.

Rules:
- Only the fields the file defines are written; everything else the admin
  saved in the UI (for example ldap_sync_local) is preserved.
- Several base DNs collapse to their common domain root, because the listed
  containers do not cover every user of the directory.
- DOOTASK_LDAP_FROM_ENV=off disables the synchronisation completely.
"""
import ast
import logging
import os
from pathlib import Path

from . import db

log = logging.getLogger(__name__)

LOGIN_ATTRIBUTES = ("cn", "uid", "mail", "sAMAccountName", "userPrincipalName")
DEFAULT_LOGIN_ATTRIBUTE = "mail"


def parse_env_file(path):
    """Parse a PHP-style .env file into strings (lists stay lists)."""
    values = {}
    for raw in Path(path).read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if not key:
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        else:
            try:
                parsed = ast.literal_eval(value)
            except (ValueError, SyntaxError):
                parsed = None
            if isinstance(parsed, (list, tuple)):
                value = [str(item).strip() for item in parsed if str(item).strip()]
        values[key] = value
    return values


def domain_root(base_dns):
    """Longest DC suffix shared by every base DN."""
    suffixes = []
    for dn in base_dns:
        rdns = [part.strip() for part in str(dn).split(",") if part.strip()]
        suffix = []
        for rdn in reversed(rdns):
            if rdn.lower().startswith("dc="):
                suffix.insert(0, rdn)
            else:
                break
        suffixes.append(suffix)
    common = []
    for parts in zip(*suffixes):
        if len({part.lower() for part in parts}) != 1:
            break
        common.append(parts[0])
    return ",".join(common)


def base_dns_of(values):
    raw = values.get("LDAP_Base_DN") or values.get("LDAP_BASE_DN") or ""
    items = raw if isinstance(raw, (list, tuple)) else [raw]
    return [str(item).strip() for item in items if str(item).strip()]


def build_config(values):
    """Translate parsed .env values into the thirdAccessSetting fields."""
    host = str(values.get("LDAP_SERVER") or "").strip()
    user_dn = str(values.get("LDAP_Bind_DN") or "").strip()
    password = str(values.get("LDAP_Bind_DN_PASSWORD") or "")
    if not host or not user_dn or not password:
        return None
    secure = host.lower().startswith("ldaps://")
    if host.lower().startswith("ldap://"):
        host = host[7:].strip()
    port = str(values.get("LDAP_PORT") or "").strip()
    try:
        port = int(port) if port else (636 if secure else 389)
    except ValueError:
        port = 636 if secure else 389
    bases = base_dns_of(values)
    base_dn = ""
    if len(bases) == 1:
        base_dn = bases[0]
    elif bases:
        base_dn = domain_root(bases) or bases[0]
    attribute = str(values.get("LDAP_Login_Attr") or "").strip()
    if attribute not in LOGIN_ATTRIBUTES:
        attribute = DEFAULT_LOGIN_ATTRIBUTE
    return {"ldap_open": "open", "ldap_host": host, "ldap_port": port, "ldap_user_dn": user_dn,
            "ldap_password": password, "ldap_base_dn": base_dn, "ldap_login_attr": attribute}


def sync(settings):
    """Write the .env derived LDAP settings; returns the stored group or None."""
    if os.environ.get("DOOTASK_LDAP_FROM_ENV", "on").strip().lower() in ("off", "0", "false", "no"):
        return None
    path = Path(settings.env_file)
    if not path.is_file():
        return None
    try:
        values = parse_env_file(path)
    except OSError:
        log.exception("LDAP env file %s is unreadable", path)
        return None
    config = build_config(values)
    if not config:
        log.info("LDAP settings unchanged: %s carries no usable directory credentials", path)
        return None
    from .domains.account_common import stored_setting
    try:
        with db.transaction() as connection:
            existing = db.setting(connection, "thirdAccessSetting") or {}
            merged = {**existing, **config}
            if merged == existing:
                return None
            stored_setting(connection, "thirdAccessSetting", merged)
    except Exception:
        log.exception("LDAP settings from %s could not be stored", path)
        return None
    log.info("LDAP settings synchronised from %s (base_dn=%s login_attr=%s)",
             path, config["ldap_base_dn"], config["ldap_login_attr"])
    return merged
