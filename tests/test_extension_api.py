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

"""The declared extension API must stay importable and host-neutral."""

import asyncio
import importlib
import warnings

import pytest

from ansys.fluent.mcp.common import config
from ansys.fluent.mcp.common.base import (
    _OBSERVER_FACTORIES,
    FluentLeafMCP,
    register_run_code_observer_factory,
)
from ansys.fluent.mcp.extension import EXTENSION_API, EXTENSION_MEMBERS


@pytest.mark.parametrize("module_name", sorted(EXTENSION_API))
def test_every_extension_name_exists(module_name):
    module = importlib.import_module(module_name)
    missing = [name for name in EXTENSION_API[module_name] if not hasattr(module, name)]
    assert not missing, f"{module_name} is missing {missing}"
    assert not [name for name in EXTENSION_API[module_name] if name.startswith("_")]


@pytest.mark.parametrize("target", sorted(EXTENSION_MEMBERS))
def test_every_extension_member_exists(target):
    module_name, class_name = target.split(":")
    cls = getattr(importlib.import_module(module_name), class_name)
    missing = [name for name in EXTENSION_MEMBERS[target] if not hasattr(cls, name)]
    assert not missing, f"{target} is missing {missing}"


def test_observer_factory_registration_is_idempotent():
    def factory():
        return None

    try:
        register_run_code_observer_factory(factory)
        register_run_code_observer_factory(factory)
        assert _OBSERVER_FACTORIES.count(factory) == 1
    finally:
        while factory in _OBSERVER_FACTORIES:
            _OBSERVER_FACTORIES.remove(factory)


def test_new_env_prefix_wins_over_legacy_prefix():
    env = {"FLUENT_MCP_LOG_LEVEL": "DEBUG", "FLUIDS_MCP_LOG_LEVEL": "ERROR"}
    assert config.env_var("LOG_LEVEL", env) == ("FLUENT_MCP_LOG_LEVEL", "DEBUG")


def test_legacy_env_prefix_is_read_with_deprecation_warning(monkeypatch):
    monkeypatch.setattr(config, "_WARNED_LEGACY", set())
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        assert config.env_value("LOG_LEVEL", {"FLUIDS_MCP_LOG_LEVEL": "ERROR"}) == "ERROR"
    assert any(issubclass(w.category, DeprecationWarning) for w in caught)
    assert config.load_config({"FLUIDS_MCP_LOG_LEVEL": "ERROR"}).log_level == "ERROR"


class _HostLeaf(FluentLeafMCP):
    leaf_name = "custom"

    def extra_recovery(self, product):
        return {"activate_tool": "start_custom", "activate_args": {"product": product}}

    def toolset_catalogue(self):
        catalog = super().toolset_catalogue()
        catalog["custom"] = {"description": "d", "skill": "s", "tools": ["connect"]}
        return catalog


class _Backend:
    label = "fake"

    def is_connected(self):
        return False


def test_host_hooks_shape_recovery_and_toolsets():
    leaf = _HostLeaf(backends={"fake": _Backend()}, expose_tools=["connect", "get_state"])
    payload = leaf._not_connected("get_state")
    assert "start_custom" in payload["hint"]
    assert payload["product"] == "custom"
    assert payload["next_tool"] == "connect"
    assert leaf.exposed_tools == frozenset({"connect", "get_state"})
    assert "custom" in {toolset["name"] for toolset in leaf.build_toolsets()}


def test_run_read_shares_the_session_lock():
    from ansys.fluent.mcp.solve.backends.pyfluent import PyFluentBackend

    backend = PyFluentBackend()
    assert asyncio.run(backend.run_read(lambda: 42)) == 42
