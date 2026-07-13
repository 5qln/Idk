"""Isolated constitutional and state checks for the canonical plugin."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(_args: dict, **_kwargs) -> str:
    checks = {
        "canonical_seal": False,
        "historical_pipeline": False,
        "plugin_state_round_trip": False,
    }
    details = {}
    with tempfile.TemporaryDirectory(prefix="5qln-idk-selftest-") as temporary:
        env = os.environ.copy()
        env["IDK_PLUGIN_STATE_ROOT"] = str(Path(temporary) / "state")

        seal = subprocess.run(
            [sys.executable, str(ROOT / "bin" / "lint.py"), "--seal", str(ROOT / "codex.md")],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        checks["canonical_seal"] = seal.returncode == 0
        if not checks["canonical_seal"]:
            details["canonical_seal"] = "sealed Codex verification failed"

        pipeline = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "intake.py"), "selftest"],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        checks["historical_pipeline"] = pipeline.returncode == 0
        if not checks["historical_pipeline"]:
            details["historical_pipeline"] = "canonical historical pipeline check failed"

        state_test = subprocess.run(
            [sys.executable, "-m", "idk_plugin.selftest_runner"],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        checks["plugin_state_round_trip"] = state_test.returncode == 0
        runner_checks = {
            "schema_ok": False,
            "migration_ok": False,
            "gate_order_ok": False,
            "headless_cycle_rejected": False,
            "human_attestation_required": False,
            "return_question_required_for_v": False,
            "scope_isolation_ok": False,
        }
        if checks["plugin_state_round_trip"]:
            try:
                runner_checks.update(json.loads(state_test.stdout.strip().splitlines()[-1]))
            except (IndexError, json.JSONDecodeError, TypeError):
                checks["plugin_state_round_trip"] = False
        if not checks["plugin_state_round_trip"]:
            details["plugin_state_round_trip"] = "isolated plugin state round trip failed"

    required = {
        "contract_ok": (ROOT / "plugin.yaml").is_file() and (ROOT / "__init__.py").is_file(),
        "seal_ok": checks["canonical_seal"],
        **runner_checks,
    }
    return json.dumps(
        {
            "ok": all(checks.values()) and all(required.values()),
            "action": "self_test",
            "isolated": True,
            "checks": checks,
            "details": details,
            **required,
            "tested_at": datetime.now(timezone.utc).isoformat(),
        },
        sort_keys=True,
    )
