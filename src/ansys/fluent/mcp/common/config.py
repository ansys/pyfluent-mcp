# Copyright (C) 2026 Synopsys, Inc. and ANSYS, Inc. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
#
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Centralized environment-variable configuration for PyFluent MCP.

Every ``FLUENT_MCP_*`` variable is read once at startup and validated. ``validate_config()``
is called from each leaf's CLI entry point so a typo or out-of-range
value fails fast with a clear message instead of silently corrupting
runtime behavior later.

The earlier ``FLUIDS_MCP_*`` spelling of each variable is still read when the
``FLUENT_MCP_*`` one is unset, with a ``DeprecationWarning``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import logging
import os
from typing import Mapping, Optional
import warnings as _warnings

logger = logging.getLogger("ansys.fluent.mcp.config")

ENV_PREFIX = "FLUENT_MCP_"
"""Prefix of every environment variable this package reads."""

LEGACY_ENV_PREFIX = "FLUIDS_MCP_"
"""Deprecated prefix, still read when the ``FLUENT_MCP_*`` variable is unset."""

_SETTINGS: tuple[str, ...] = (
    "HTTP_TIMEOUT",
    "VERIFY_TLS",
    "API_OBJECTS_PATH",
    "CACHE_DIR",
    "CA_BUNDLE",
    "LOG_LEVEL",
    "SESSION_LOGS",
    "DISABLE_SESSION_LOGS",
    "SESSION_LOG_DIR",
    "SESSION_LOG_LEVEL",
    "HOST_CONTRACT",
    "SETTINGS_JSON",
    "BATCH_FAMILY_LIMIT",
    "STRICT_VALIDATION",
    "MAX_STATE_BYTES",
    "BACKEND_TRACE",
)

# Public allow-list of recognized environment variables. A startup warning is emitted
# for any ``FLUENT_MCP_*`` (or legacy ``FLUIDS_MCP_*``) environment variable on the
# process that is NOT in this set so users catch typos like ``FLUENT_MCP_HTTP_TIMOUT``.
_KNOWN_ENV_VARS: frozenset[str] = frozenset(
    prefix + setting for prefix in (ENV_PREFIX, LEGACY_ENV_PREFIX) for setting in _SETTINGS
)

# Variables declared by host packages that build on this one (see ``register_known_env_vars``).
_REGISTERED_ENV_VARS: set[str] = set()

_WARNED_LEGACY: set[str] = set()


def env_var(setting: str, env: Optional[Mapping[str, str]] = None) -> tuple[str, Optional[str]]:
    """Return the variable name and value for one setting.

    ``FLUENT_MCP_<setting>`` wins. The deprecated ``FLUIDS_MCP_<setting>`` is
    read only when it is unset, and warns once per process.

    Parameters
    ----------
    setting : str
        Setting name without prefix, for example ``"HTTP_TIMEOUT"``.
    env : Optional[Mapping[str, str]]
        Environment mapping to read instead of the process environment.

    Returns
    -------
    tuple[str, Optional[str]]
        The name that supplied the value (the ``FLUENT_MCP_*`` name when unset)
        and the raw value, or ``None``.
    """
    src = os.environ if env is None else env
    name = ENV_PREFIX + setting
    if name in src:
        return name, src[name]
    legacy = LEGACY_ENV_PREFIX + setting
    if legacy in src:
        if legacy not in _WARNED_LEGACY:
            _WARNED_LEGACY.add(legacy)
            _warnings.warn(
                f"{legacy} is deprecated; set {name} instead.", DeprecationWarning, stacklevel=2
            )
        return legacy, src[legacy]
    return name, None


def env_value(setting: str, env: Optional[Mapping[str, str]] = None) -> Optional[str]:
    """Return the raw value of one setting (see :func:`env_var`), or ``None``.

    Parameters
    ----------
    setting : str
        Setting name without prefix, for example ``"HTTP_TIMEOUT"``.
    env : Optional[Mapping[str, str]]
        Environment mapping to read instead of the process environment.

    Returns
    -------
    Optional[str]
        The raw value, or ``None`` when neither spelling is set.
    """
    return env_var(setting, env)[1]


def register_known_env_vars(*names: str) -> None:
    """Declare additional environment variables read by a host package.

    Hosts that extend this package and share its variable prefix register the
    variables they own so the unknown-variable typo warning only fires for
    genuinely unknown names.

    Parameters
    ----------
    *names : str
        Environment variable names to accept as known.

    Returns
    -------
    None
        The function completes through its side effects.
    """
    _REGISTERED_ENV_VARS.update(name for name in names if isinstance(name, str) and name)


def known_env_vars() -> frozenset[str]:
    """Return every recognized environment variable name.

    Returns
    -------
    frozenset[str]
        Built-in names plus names registered through ``register_known_env_vars``.
    """
    return _KNOWN_ENV_VARS | frozenset(_REGISTERED_ENV_VARS)


@dataclass(frozen=True)
class FluentMCPConfig:
    """Resolved configuration values."""

    http_timeout: float = 300.0
    verify_tls: bool = True
    api_objects_path: Optional[str] = None
    log_level: str = "INFO"
    warnings: tuple[str, ...] = field(default_factory=tuple)


class ConfigError(ValueError):
    """Raised when an environment variable is set to an invalid value."""


def parse_bool(name: str, raw: str, *, default: bool) -> bool:
    """Parse a Boolean configuration value from text.

    Parameters
    ----------
    name : str
        Name of the object, module, or setting being processed.
    raw : str
        Raw string value to parse or validate.
    default : bool
        Default value used by the caller when no explicit value is available.

    Returns
    -------
    bool
        Parsed boolean value.
    """
    val = raw.strip().lower()
    if val in {"1", "true", "yes", "on"}:
        return True
    if val in {"0", "false", "no", "off"}:
        return False
    raise ConfigError(
        f"{name}={raw!r} is not a valid boolean (expected one of 1/0/true/false/yes/no/on/off)."
    )


def parse_float(name: str, raw: str, *, minimum: float = 0.0) -> float:
    """Parse a floating-point configuration value from text.

    Parameters
    ----------
    name : str
        Name of the object, module, or setting being processed.
    raw : str
        Raw string value to parse or validate.
    minimum : float
        Lowest accepted numeric value.

    Returns
    -------
    float
        Parsed floating-point value.
    """
    try:
        v = float(raw)
    except ValueError as exc:
        raise ConfigError(f"{name}={raw!r} is not a valid number.") from exc
    if v <= minimum:
        raise ConfigError(f"{name}={raw!r} must be > {minimum}.")
    return v


def load_config(env: Optional[dict[str, str]] = None) -> FluentMCPConfig:
    """Read and validate every recognized environment variable.

    Pass ``env`` to inject a synthetic environment for unit tests.
    Unknown ``FLUENT_MCP_*`` (or legacy ``FLUIDS_MCP_*``) variables produce a
    warning string in the returned config (also logged at WARNING level), but
    do not abort.

    Parameters
    ----------
    env : Optional[dict[str, str]]
        Environment mapping to read instead of the process environment.

    Returns
    -------
    FluentMCPConfig
        Result produced by the function.
    """
    src = os.environ if env is None else env
    warnings: list[str] = []

    # Detect typos in prefixed env vars.
    known = known_env_vars()
    for key in src:
        if key.startswith((ENV_PREFIX, LEGACY_ENV_PREFIX)) and key not in known:
            msg = (
                f"Unknown environment variable {key!r} (ignored). Known variables: {sorted(known)}"
            )
            warnings.append(msg)
            logger.warning(msg)

    http_timeout = 300.0
    name, raw = env_var("HTTP_TIMEOUT", src)
    if raw:
        http_timeout = parse_float(name, raw, minimum=0.0)

    verify_tls = True
    name, raw = env_var("VERIFY_TLS", src)
    if raw is not None:
        verify_tls = parse_bool(name, raw, default=True)
    if not verify_tls:
        warnings.append(
            f"{name} is disabled; HTTP backends will not "
            "verify server certificates. Use only on trusted networks."
        )

    name, raw = env_var("LOG_LEVEL", src)
    log_level = (raw or "INFO").upper()
    if log_level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
        raise ConfigError(f"{name}={log_level!r} must be one of DEBUG/INFO/WARNING/ERROR/CRITICAL.")

    return FluentMCPConfig(
        http_timeout=http_timeout,
        verify_tls=verify_tls,
        api_objects_path=env_value("API_OBJECTS_PATH", src),
        log_level=log_level,
        warnings=tuple(warnings),
    )


def validate_config(env: Optional[dict[str, str]] = None) -> FluentMCPConfig:
    """Validate configuration.

    Alias of :func:`load_config` that raises :class:`ConfigError` on any issue.
    Call once from each CLI entry point.

    Parameters
    ----------
    env : Optional[dict[str, str]]
        Environment mapping to read instead of the process environment.

    Returns
    -------
    FluentMCPConfig
        Result produced by the function.
    """
    return load_config(env=env)


#: Deprecated alias of :class:`FluentMCPConfig`, kept for existing integrations.
FluidsMCPConfig = FluentMCPConfig

__all__ = [
    "ENV_PREFIX",
    "LEGACY_ENV_PREFIX",
    "FluentMCPConfig",
    "FluidsMCPConfig",
    "ConfigError",
    "env_value",
    "env_var",
    "known_env_vars",
    "load_config",
    "parse_bool",
    "parse_float",
    "register_known_env_vars",
    "validate_config",
]
