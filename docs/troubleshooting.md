
# Troubleshooting and Incident Documentation

## Overview

This document records technical incidents encountered during
the Linux Server Administration and Automation project.

The objective is to demonstrate systematic troubleshooting,
log analysis, root cause investigation, remediation and
recovery verification.

## Incident Summary

| ID | Incident | Status |
|---|---|---|
| INC-001 | VirtualBox startup failure | Resolved |
| INC-002 | Slow Ubuntu startup | Improved, cause unconfirmed |
| INC-003 | Host-only network driver failure | Resolved |
| INC-004 | Ubuntu kernel trace and boot freeze | Recovered |
| INC-005 | Terminal input visibility issue | Resolved |
| INC-006 | Simulated Nginx service outage | Recovered |

---

## INC-001 - VirtualBox Startup Failure

### Symptoms

VirtualBox failed to start the Ubuntu virtual machine.

Reported errors included:

- E_FAIL
- Process exit code 0xc0000409
- VirtualBox hardening validation failure

### Investigation

The VirtualBox hardening log was inspected.

The following error was identified:

    VERR_SUP_VP_NOT_SIGNED_WITH_BUILD_CERT (-5657)

The log indicated a certificate mismatch between
VirtualBoxVM.exe and the expected driver build certificate.

### Remediation

1. Attempted a normal Windows restart.
2. Attempted VirtualBox installation repair.
3. Identified missing installer source files.
4. Extracted the original VirtualBox installer.
5. Recovered the appropriate AMD64 MSI installer.
6. Successfully completed the repair operation.
7. Restarted Windows.
8. Retested virtual machine startup.

### Verification

Ubuntu successfully reached its boot menu and subsequently
completed installation and startup.

### Root Cause Assessment

A VirtualBox certificate mismatch was identified.

The underlying reason for the mismatch was not established.

Windows security protections were not disabled.

### Lessons Learned

- Inspect application logs before reinstalling software.
- Retain original installation packages.
- Verify recovery after repairing software or drivers.

---

## INC-002 - Slow Ubuntu Startup

### Symptoms

Ubuntu initially required approximately two minutes to boot.

### Investigation

The following commands were used:

    systemd-analyze
    systemd-analyze blame
    systemd-analyze critical-chain

Initial measurements:

| Boot Phase | Duration |
|---|---:|
| Kernel | 113.116 seconds |
| Userspace | 7.100 seconds |
| Total | 120.216 seconds |

Most of the delay occurred during kernel initialisation.

### Resolution Status

Later boot measurements demonstrated improved performance.

The precise reason for the original startup delay remains
unconfirmed.

### Lessons Learned

- Distinguish kernel startup from userspace startup.
- Measure performance before changing resource allocation.
- Avoid unnecessary configuration changes.

---

## INC-003 - VirtualBox Host-Only Network Driver Failure

### Symptoms

VirtualBox failed to create a host-only network adapter.

The Windows adapter status was reported as:

    Not Present

### Investigation

Windows PowerShell and PnPUtil were used to inspect:

- Existing network adapters.
- Installed driver packages.
- VirtualBox networking driver files.
- Windows device installation logs.

Diagnostic commands included:

    Get-NetAdapter -IncludeHidden
    pnputil /enum-drivers

The Windows SetupAPI device installation log was inspected:

    C:\Windows\INF\setupapi.dev.log

The investigation identified:

    CM_PROB_DISABLED (0x16)

This indicated that the network device was disabled.

### Remediation

The VirtualBox host-only driver package was registered
using Administrator PowerShell.

The affected device was then enabled:

    pnputil /enable-device "ROOT\NET\0002"

The device instance identifier was specific to this lab.

### Verification

The adapter status changed from Not Present to Up.

Verified configuration:

| Parameter | Result |
|---|---|
| Windows interface | Ethernet 2 |
| IPv4 address | 192.168.56.1 |
| Subnet mask | 255.255.255.0 |
| Link speed | 1 Gbps |
| Adapter status | Up |

VirtualBox successfully recognised the host-only adapter.

Bidirectional connectivity between Windows and Ubuntu
was subsequently verified with zero packet loss.

### Root Cause Assessment

The immediate cause was a disabled network device.

The reason the device originally became disabled remains
unknown.

### Lessons Learned

- Driver registration does not guarantee device availability.
- Administrator privileges are required for driver management.
- Windows device installation logs provide valuable evidence.
- Targeted remediation can avoid unnecessary reinstallation.

---

## INC-004 - Ubuntu Kernel Trace and Boot Freeze

### Symptoms

Ubuntu displayed a kernel diagnostic trace and became
unresponsive during startup.

### Investigation

The visible diagnostic trace contained references to:

- Kernel memory fault handling.
- CPU speculative execution mitigation routines.
- CPU register information.

Previous boot logs were inspected using:

    sudo journalctl -k -b -1 -p warning --no-pager

Historical warnings included virtual CPU timing and
virtual graphics driver messages.

The complete diagnostic trace from the failed boot was
not available.

### Remediation

1. Attempted to recover terminal access.
2. Shut down the unresponsive virtual machine.
3. Temporarily disabled the second network adapter.
4. Successfully booted Ubuntu using NAT networking.
5. Inspected kernel warnings and boot performance.
6. Reviewed virtual display settings.
7. Re-enabled the second network adapter.
8. Successfully booted with both network adapters.

### Verification

| Recorded Boot | Duration |
|---|---:|
| Original slow boot | 120.216 seconds |
| Recovery boot | 50.448 seconds |
| Successful dual-adapter boot | 14.872 seconds |

The final recorded boot time was approximately 87.6%
lower than the original measurement.

Both network interfaces were subsequently configured
and verified.

### Root Cause Assessment

The exact cause of the kernel freeze remains unconfirmed.

The successful boot with both adapters enabled means
the second adapter cannot be conclusively identified
as the root cause.

### Lessons Learned

- Change one configuration variable at a time.
- Preserve diagnostic evidence where possible.
- Distinguish confirmed causes from hypotheses.
- Maintain recovery snapshots before major changes.

---

## INC-005 - Terminal Input Visibility Issue

### Symptoms

Characters entered at the normal Ubuntu command prompt
were not visible.

The problem occurred during password management.

### Investigation

The terminal appeared to have abnormal input echo settings.

### Remediation

Terminal settings were restored using:

    stty sane

### Verification

Normal command input visibility was restored.

The Ubuntu account password was subsequently changed
successfully.

### Lessons Learned

- Password input is normally hidden.
- Normal command input should remain visible.
- Terminal configuration problems do not necessarily
  indicate operating system failure.
- Credentials must never be entered at a normal shell
  prompt or shared in documentation.

---

## INC-006 - Simulated Nginx Service Outage

### Incident Type

Controlled service availability test.

### Objective

Verify that the Python monitoring script detects service
and HTTP failures and recognises successful recovery.

### Incident Simulation

Nginx was deliberately stopped:

    sudo systemctl stop nginx

Service status was verified:

    systemctl is-active nginx

The monitoring script was executed:

    python3 scripts/healthcheck.py

### Observed Failure

Recorded on 5 December 2026 at 04:28:02 UTC.

| Monitoring Component | Result |
|---|---|
| Disk utilisation | PASS |
| Nginx service | FAIL |
| HTTP endpoint | FAIL |

The HTTP check reported a connection refusal.

### Recovery

Nginx was started again:

    sudo systemctl start nginx

The monitoring script was executed again.

### Recovery Verification

Recorded at 04:28:37 UTC.

| Monitoring Component | Result |
|---|---|
| Disk utilisation | PASS |
| Nginx service | PASS |
| HTTP endpoint | PASS |
| Overall status | PASS |
| Recovery exit code | 0 |

The two recorded monitoring checks were approximately
35 seconds apart.

This represents the interval between recorded checks,
not a formal incident response performance measurement.

### Lessons Learned

- A stopped service can cause application-level failures.
- Independent monitoring checks provide better visibility.
- Recovery must be verified rather than assumed.
- Monitoring and remediation should remain separate.

---

## Troubleshooting Methodology

The following methodology was applied throughout the project:

1. Identify and reproduce the problem.
2. Collect relevant diagnostic evidence.
3. Analyse logs and error messages.
4. Form a possible explanation.
5. Apply a targeted corrective action.
6. Verify system recovery.
7. Document results and remaining uncertainties.

## Tools and Skills Demonstrated

- Windows PowerShell
- PnPUtil
- Windows SetupAPI logs
- VirtualBox hardening logs
- Linux journalctl
- systemd-analyze
- systemctl
- Linux networking commands
- Python health monitoring
- Incident documentation
- Recovery verification

## Limitations

Not every incident had a conclusively established root cause.

The Nginx outage was a controlled lab simulation rather
than an external attack or production security incident.

This report distinguishes observed evidence, suspected
causes and verified remediation outcomes.

Sensitive credentials, private keys and raw diagnostic
identifiers are excluded from publication.
