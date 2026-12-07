# HA Automation Guard & YAML Doctor (`ha-automation-guard`)

**Zero-dependency Home Assistant 2026.11+ Built-in Marketplace (HACS) Custom Component, YAML Linter & Energy Peak Tariff Blueprint.**  
Catch hardcoded secrets, deprecated `service:`/`platform:` syntax, missing `id:`/`mode:` fields, infinite trigger-action loops, shell-command template injection, and unsafe LLM/Voice Assist exposure of locks & alarms before reloading Home Assistant.

- **Live Interactive YAML Doctor Playground:** https://ontechnologyco.github.io/ha-automation-guard/
- **Download Release `v1.0.0`:** https://github.com/OnTechnologyCo/ha-automation-guard/releases/latest

## 8 Deterministic HA 2026.11+ Preflight Checks
1. `HARDCODED_SECRET_YAML` — Flags hardcoded API keys/passwords/tokens instead of `!secret`.
2. `DEPRECATED_SERVICE_KEY` — Flags legacy `service:` calls (upgrade to `action:`).
3. `DEPRECATED_TRIGGER_PLATFORM` — Flags legacy `platform:` triggers (upgrade to `trigger:`).
4. `MISSING_AUTOMATION_ID` — Flags automations missing `id:` (breaks HA UI Trace Debugger).
5. `MISSING_MODE_SPEC` — Flags missing explicit `mode: single|restart|queued|parallel`.
6. `INFINITE_LOOP_RISK` — Detects entities referenced in both triggers and actions without `delay:`.
7. `UNSAFE_SHELL_COMMAND` — Flags `shell_command:` with Jinja interpolation or piped `curl | sh`.
8. `LLM_ASSIST_EXPOSURE` — Flags `lock.*` / `alarm_control_panel.*` / `cover.garage*` exposed to Assist/Conversation.

## Installation (Home Assistant 2026.11+ Marketplace / HACS)
1. In Home Assistant **Marketplace (HACS)**, add custom repository `https://github.com/OnTechnologyCo/ha-automation-guard` (Category: **Integration**).
2. Restart Home Assistant and call `ha_automation_guard.lint_yaml` or import [`blueprints/automation/energy_peak_guard.yaml`](./blueprints/automation/energy_peak_guard.yaml).

## Run Automated Tests
```bash
python -m unittest -v test_ha_linter.py
```

## License
MIT License — Copyright (c) 2026 OnTechnologyCo.
