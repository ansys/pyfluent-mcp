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

"""Supported API for applications that embed or extend this package.

Applications may build their own MCP servers, backends and tools on top of
this package. They should import only the names listed here and call or
override only the members listed in :data:`EXTENSION_MEMBERS`. Everything
else, including any other name that starts with an underscore, is internal
and can change without notice.

Removing or renaming a listed name is a breaking change and needs a
deprecation period. ``tests/test_extension_api.py`` checks that every
listed name exists.
"""

from __future__ import annotations

#: Module path to the public names extensions may import from it.
EXTENSION_API: dict[str, tuple[str, ...]] = {
    "ansys.fluent.mcp.common.activity_logging": (
        "TOOL_LOGGER",
        "sanitize_args",
        "summarise_result",
    ),
    "ansys.fluent.mcp.common.backend": ("Backend",),
    "ansys.fluent.mcp.common.backend_trace": ("register_frames_to_skip",),
    "ansys.fluent.mcp.common.base": (
        "FluentLeafMCP",
        "register_run_code_observer_factory",
        "typed_guard",
    ),
    "ansys.fluent.mcp.common.config": (
        "ConfigError",
        "ENV_PREFIX",
        "FluentMCPConfig",
        "LEGACY_ENV_PREFIX",
        "env_value",
        "env_var",
        "load_config",
        "parse_bool",
        "parse_float",
        "register_known_env_vars",
        "validate_config",
    ),
    "ansys.fluent.mcp.common.domain_tools": (
        "DomainTool",
        "DomainToolSpec",
        "schema_from_signature",
    ),
    "ansys.fluent.mcp.common.errors": (
        "BackendUnavailableError",
        "DiscoveryError",
        "FluentMCPError",
        "InvalidArgumentsError",
        "NotConnectedError",
        "UpstreamError",
    ),
    "ansys.fluent.mcp.common.file_handlers": ("find_all_handlers",),
    "ansys.fluent.mcp.common.models": (
        "CapabilityInfo",
        "ConnectResult",
        "ConnectionTarget",
        "RunCodeResult",
        "SessionStatus",
    ),
    "ansys.fluent.mcp.common.path_descriptor": ("CommandArgument", "PathDescriptor"),
    "ansys.fluent.mcp.common.session_logging": (
        "ENV_DISABLE",
        "ENV_ENABLE",
        "get_latest_log_path",
        "get_latest_session_dir",
        "get_session_log_dir",
        "init_session_logging",
        "register_env_snapshot_prefix",
        "register_log_root",
    ),
    "ansys.fluent.mcp.common.telemetry": ("get_default_telemetry",),
    "ansys.fluent.mcp.common.text_match": ("edit_distance_le_one", "fuzzy_normalize"),
    "ansys.fluent.mcp.common.timings": ("get_collector",),
    "ansys.fluent.mcp.common.validation": ("validate_python_source",),
    "ansys.fluent.mcp.solve": ("SolveMCP",),
    "ansys.fluent.mcp.solve.backends.composite": ("SolveCompositeBackend",),
    # The source of this module is also shipped verbatim to a solver on
    # another machine, so it must keep importing only the standard library
    # and PyFluent.
    "ansys.fluent.mcp.solve.backends.introspection": (
        "normalise_attr_path",
        "resolve_path",
        "shared_active_checks",
    ),
    "ansys.fluent.mcp.solve.backends.mesh_report_parsers": (
        "parse_mesh_check",
        "parse_mesh_quality",
    ),
    "ansys.fluent.mcp.solve.backends.pyfluent": (
        "PyFluentBackend",
        "read_family_state",
        "resolve_fluent_launch_config",
    ),
    "ansys.fluent.mcp.solve.catalog.help": ("cache_dir",),
    "ansys.fluent.mcp.solve.catalog.index": ("ApiEntry", "ApiIndex"),
    "ansys.fluent.mcp.solve.catalog.retriever": (
        "LexicalApiRetriever",
        "get_api_retriever_for_session",
        "get_default_api_retriever",
    ),
    "ansys.fluent.mcp.solve.catalog.schema": ("load_settings_schema",),
    "ansys.fluent.mcp.solve.lib.compare_tools": (
        "collect_compare_snapshot",
        "compare_files",
        "diff_snapshots",
        "ephemeral_pyfluent_backend",
        "format_compare_summary",
        "shorten_value",
        "split_diff_path",
    ),
    "ansys.fluent.mcp.solve.lib.discovery_tools": ("list_fields_impl",),
    "ansys.fluent.mcp.solve.lib.domain_tools": ("get_solve_domain_tools",),
    "ansys.fluent.mcp.solve.lib.mesh_tools": ("mesh_quality_impl",),
    "ansys.fluent.mcp.solve.lib.pattern": ("expand_pattern", "is_pattern"),
    "ansys.fluent.mcp.solve.lib.schema_probe_tools": ("describe_path_impl",),
}

#: ``module:Class`` to the members extensions may call or override. Server
#: subclasses register their own tools and resources by overriding the
#: underscore-prefixed ``_register_*`` methods listed here and calling ``super()``.
EXTENSION_MEMBERS: dict[str, tuple[str, ...]] = {
    "ansys.fluent.mcp.common.base:FluentLeafMCP": (
        "_not_connected",
        "_register_domain_tools",
        "_register_resources",
        "_register_tools",
        "_resolve_domain_backend",
        "backend",
        "build_toolsets",
        "connect_recovery",
        "exposed_tools",
        "extra_recovery",
        "owning_product",
        "register_run_code_observer",
        "tool",
        "tool_annotations_for",
        "toolset_catalogue",
    ),
    "ansys.fluent.mcp.solve.backends.pyfluent:PyFluentBackend": (
        "adopt_session",
        "api_retriever",
        "discover_named_objects",
        "is_connected",
        "mark_disconnected",
        "prepare_execution_tree",
        "read_solver_file",
        "require_solver",
        "run_exclusive",
        "run_read",
        "session_kind",
        "settings_root",
        "solver_scratch_path",
        "validate_write_target",
    ),
    "ansys.fluent.mcp.solve.backends.composite:SolveCompositeBackend": ("pyfluent_backend",),
    "ansys.fluent.mcp.solve:SolveMCP": ("DEFAULT_TOOLS",),
}

__all__ = ["EXTENSION_API", "EXTENSION_MEMBERS"]
