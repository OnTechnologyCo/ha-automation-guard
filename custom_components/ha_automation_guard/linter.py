"""Zero-dependency Home Assistant 2026.11+ YAML & Automation preflight linter."""

from __future__ import annotations

import re
from typing import Any, Dict, List

HARDCODED_SECRET_RE = re.compile(
    r"(?im)^(\s*(?:api_key|password|token|secret|webhook_id|bearer_token)\s*:\s*)(?!\!secret\b)[\"']?([A-Za-z0-9._:/+=-]{12,})[\"']?"
)
LEGACY_SERVICE_RE = re.compile(r"(?m)^\s*-?\s*service\s*:\s*[a-z0-9_]+\.[a-z0-9_]+")
LEGACY_PLATFORM_TRIGGER_RE = re.compile(r"(?m)^\s*-?\s*platform\s*:\s*(?:state|time|numeric_state|mqtt|webhook|sun|zone)\b")
SHELL_INJECTION_RE = re.compile(r"(?im)^\s*shell_command\s*:[\s\S]{0,400}(?:\{\{.*?\}\}|curl\b[^\n]*\|\s*(?:sh|bash))")
SENSITIVE_ASSIST_RE = re.compile(r"(?im)(?:expose_entities|assist_satellite|conversation)[\s\S]{0,250}\b(?:lock\.|alarm_control_panel\.|cover\.garage)")
ENTITY_REF_RE = re.compile(r"\b(?:light|switch|climate|lock|fan|cover|script|input_boolean)\.[a-z0-9_]+\b")


def lint_ha_yaml(yaml_text: str, filename: str = "automations.yaml") -> Dict[str, Any]:
    text = str(yaml_text or "")
    findings: List[Dict[str, Any]] = []
    penalty = 0

    def add(rule: str, severity: str, weight: int, message: str, fix: str) -> None:
        nonlocal penalty
        penalty += weight
        findings.append({"file": filename, "rule": rule, "severity": severity, "message": message, "fix": fix})

    # 1. Hardcoded secrets instead of !secret
    if HARDCODED_SECRET_RE.search(text):
        add(
            "HARDCODED_SECRET_YAML",
            "CRITICAL",
            28,
            "Hardcoded password/token/API key detected in YAML.",
            "Move credentials to secrets.yaml and reference via `!secret <key>`.",
        )

    # 2. Legacy `service:` syntax (deprecated in favor of `action:`)
    service_hits = LEGACY_SERVICE_RE.findall(text)
    if service_hits:
        add(
            "DEPRECATED_SERVICE_KEY",
            "HIGH",
            15,
            f"Found {len(service_hits)} legacy `service:` call(s) (deprecated in modern Home Assistant).",
            "Replace `service:` with `action:` for HA 2026+ compatibility.",
        )

    # 3. Legacy `platform:` trigger syntax
    trig_hits = LEGACY_PLATFORM_TRIGGER_RE.findall(text)
    if trig_hits:
        add(
            "DEPRECATED_TRIGGER_PLATFORM",
            "MEDIUM",
            12,
            f"Found {len(trig_hits)} legacy `platform:` trigger(s).",
            "Replace `platform:` with `trigger:` inside `triggers:` blocks.",
        )

    # 4. Missing automation `id:` (breaks HA Trace Debugger)
    is_automation = bool(re.search(r"(?m)^\s*-?\s*(?:alias|triggers?|trigger)\s*:", text))
    if is_automation and not re.search(r"(?m)^\s*-?\s*id\s*:\s*\S+", text):
        add(
            "MISSING_AUTOMATION_ID",
            "MEDIUM",
            10,
            "Automation is missing an explicit `id:` field (disables UI Trace Debugger).",
            "Add a unique `id: 'auto_...'` field to each automation.",
        )

    # 5. Missing explicit `mode:`
    if is_automation and not re.search(r"(?m)^\s*mode\s*:\s*(?:single|restart|queued|parallel)\b", text):
        add(
            "MISSING_MODE_SPEC",
            "LOW",
            6,
            "Automation omits explicit `mode:` (defaults to single silently).",
            "Declare `mode: single` (or `restart`/`queued`) explicitly.",
        )

    # 6. Potential infinite trigger-action feedback loop
    if is_automation and ("actions:" in text or "action:" in text):
        split_idx = text.find("actions:") if "actions:" in text else text.find("action:")
        trig_part = text[:split_idx]
        act_part = text[split_idx:]
        overlap = set(ENTITY_REF_RE.findall(trig_part)) & set(ENTITY_REF_RE.findall(act_part))
        if overlap and "delay:" not in act_part:
            add(
                "INFINITE_LOOP_RISK",
                "HIGH",
                18,
                f"Entities {sorted(overlap)} appear in both triggers and actions without a cooldown `delay:`.",
                "Add a condition guard or `delay:` cooldown with `mode: single`.",
            )

    # 7. Shell command injection risk
    if SHELL_INJECTION_RE.search(text):
        add(
            "UNSAFE_SHELL_COMMAND",
            "CRITICAL",
            25,
            "`shell_command:` embeds Jinja templates or piped curl execution.",
            "Avoid dynamic shell interpolation or sanitize inputs strictly.",
        )

    # 8. Sensitive lock/alarm exposed to LLM/Voice Assist
    if SENSITIVE_ASSIST_RE.search(text):
        add(
            "LLM_ASSIST_EXPOSURE",
            "HIGH",
            18,
            "Sensitive security entity (lock/alarm/garage) referenced near Assist/Conversation config.",
            "Disable voice/LLM exposure or require PIN confirmation for security entities.",
        )

    score = max(0, 100 - min(100, penalty))
    grade = "READY" if score >= 85 else ("REVIEW" if score >= 55 else "BLOCKED")
    return {
        "file": filename,
        "score": score,
        "grade": grade,
        "finding_count": len(findings),
        "findings": findings,
    }
