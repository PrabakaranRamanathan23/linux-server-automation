
# Testing and Validation Report

## 1. Purpose

This report documents the testing and validation performed
during the Linux Server Administration and Automation project.

The objectives are to verify infrastructure functionality,
security controls, automated monitoring, incident detection,
service recovery and backup integrity.

## 2. Test Environment

| Component | Configuration |
|---|---|
| Operating system | Ubuntu Server 24.04.5 LTS |
| Hypervisor | Oracle VirtualBox |
| Administration host | Windows 11 |
| Server hostname | linux-lab-01 |
| Server private IP | 192.168.56.10 |
| Administration host IP | 192.168.56.1 |
| Python version | 3.12.3 |
| Web server | Nginx 1.24.0 |
| Firewall | UFW |
| Scheduler | systemd timer |
| Monitoring interval | 5 minutes |

## 3. Infrastructure and Network Testing

| ID | Test | Observed Result | Status |
|---|---|---|---|
| NET-01 | Windows to Ubuntu connectivity | 4/4 packets received | PASS |
| NET-02 | Ubuntu to Windows connectivity | 4/4 packets received | PASS |
| NET-03 | Packet loss | 0% in both directions | PASS |
| NET-04 | Private static IP | 192.168.56.10/24 | PASS |
| NET-05 | NAT default gateway | 10.0.2.2 | PASS |
| NET-06 | Repository connectivity | APT update successful | PASS |
| NET-07 | Private network after reboot | SSH connection successful | PASS |

## 4. SSH Security Testing

| ID | Test | Observed Result | Status |
|---|---|---|---|
| SEC-01 | ED25519 authentication | Public key accepted | PASS |
| SEC-02 | Password-only SSH login | Permission denied | PASS |
| SEC-03 | Root SSH login setting | Disabled | PASS |
| SEC-04 | Allowed SSH users | labadmin | PASS |
| SEC-05 | SSH directory permissions | 700 | PASS |
| SEC-06 | Authorized keys permissions | 600 | PASS |
| SEC-07 | SSH configuration syntax | No errors | PASS |

Authentication evidence was obtained from the SSH service
journal and successful remote login tests.

Direct root login was verified through effective configuration,
not through a separate root authentication attempt.

## 5. Firewall Testing

| ID | Test | Observed Result | Status |
|---|---|---|---|
| FW-01 | Firewall activation | Active | PASS |
| FW-02 | Default incoming policy | Deny | PASS |
| FW-03 | Default outgoing policy | Allow | PASS |
| FW-04 | SSH access from Windows | TCP port 22 reachable | PASS |
| FW-05 | HTTP access from Windows | TCP port 80 reachable | PASS |
| FW-06 | IPv6 firewall support | Enabled | PASS |
| FW-07 | Source and interface restrictions | Rules verified | PASS |
| FW-08 | Access from separate unauthorised host | Not tested | PENDING |

The firewall permits SSH and HTTP connections from the
Windows administration host through the host-only interface.

## 6. Web Server Testing

| ID | Test | Observed Result | Status |
|---|---|---|---|
| WEB-01 | Nginx service | Active | PASS |
| WEB-02 | Local HTTP response | HTTP 200 OK | PASS |
| WEB-03 | Windows browser access | Website accessible | PASS |
| WEB-04 | Health endpoint | HTTP 200 with body OK | PASS |
| WEB-05 | Access logging | Client requests recorded | PASS |

HTTP 304 responses were observed during repeated browser
requests due to content caching.

A favicon request returned HTTP 404 because the requested
favicon resource was unavailable.

## 7. Python Health Monitoring Tests

### Default Configuration

- Disk warning threshold: 80%
- Disk critical threshold: 90%
- Monitored service: nginx
- Endpoint: http://127.0.0.1/health

### Exit Code Definitions

| Exit Code | Meaning |
|---|---|
| 0 | PASS |
| 1 | WARN |
| 2 | FAIL or invalid command-line arguments |

### Test Scenarios

| ID | Scenario | Observed Status | Exit Code |
|---|---|---|---|
| MON-01 | Healthy server | PASS | 0 |
| MON-02 | Warning threshold simulation | WARN | 1 |
| MON-03 | Critical threshold simulation | FAIL | 2 |
| MON-04 | Unreachable HTTP endpoint | FAIL | 2 |
| MON-05 | Invalid threshold configuration | Rejected | 2 |
| MON-06 | Stopped Nginx service | Service and HTTP failures | Not captured |
| MON-07 | Nginx recovery | PASS | 0 |

Exit codes for MON-01 through MON-05 were verified through
the automated integration test suite.

### Recorded Healthy Monitoring Result

    Disk usage: 40.54%
    Service status: active
    HTTP status: 200
    Response body: OK

    Passed checks: 3
    Warning checks: 0
    Failed checks: 0

    Overall status: PASS
    Exit code: 0

## 8. Automated Integration Testing

The automated tests were implemented using Python's
built-in unittest framework.

Execution command:

    python3 -m unittest discover -s tests -v

| Test Function | Result |
|---|---|
| test_critical_disk_usage | PASS |
| test_disk_warning | PASS |
| test_healthy_server | PASS |
| test_http_connection_failure | PASS |
| test_invalid_thresholds | PASS |

Initial execution:

    Ran 5 tests in 0.614s
    OK

Post-reboot execution:

    Ran 5 tests in 0.574s
    OK

Summary:

- Total tests: 5
- Passed: 5
- Failed: 0
- Errors: 0
- Recorded pass rate: 100%

These are live-environment integration tests rather than
isolated unit tests.

## 9. Automated Scheduling and Logging

| ID | Test | Observed Result | Status |
|---|---|---|---|
| AUTO-01 | Manual systemd service execution | Successful | PASS |
| AUTO-02 | Timer enabled | Active and waiting | PASS |
| AUTO-03 | Automatic execution | Trigger recorded | PASS |
| AUTO-04 | Journal output | Monitoring results recorded | PASS |
| AUTO-05 | Previous boot journal | Successfully retrieved | PASS |
| AUTO-06 | Timer after reboot | Active | PASS |

Recorded automatic execution:

    2026-12-05 04:35:04 UTC

Monitoring operates as the non-root labadmin account.

## 10. Controlled Incident and Recovery Testing

### Incident

Nginx was deliberately stopped to simulate a service outage.

Recorded failure check:

    2026-12-05 04:28:02 UTC

| Monitoring Component | Result |
|---|---|
| Disk usage | PASS |
| Nginx service | FAIL |
| HTTP endpoint | FAIL |

The HTTP monitoring component detected a connection refusal.

### Recovery

Nginx was manually started by the administrator.

Recorded recovery check:

    2026-12-05 04:28:37 UTC

| Monitoring Component | Result |
|---|---|
| Disk usage | PASS |
| Nginx service | PASS |
| HTTP endpoint | PASS |
| Overall status | PASS |
| Exit code | 0 |

The recorded checks were approximately 35 seconds apart.

This is the interval between monitoring observations,
not a formal incident response performance measurement.

## 11. Backup and Restoration Testing

| ID | Test | Observed Result | Status |
|---|---|---|---|
| BKP-01 | Configuration archive creation | Successful | PASS |
| BKP-02 | Restricted archive permissions | 600 | PASS |
| BKP-03 | Gzip integrity verification | Exit code 0 | PASS |
| BKP-04 | SHA256 verification | OK | PASS |
| BKP-05 | Secure transfer to Windows | Completed | PASS |
| BKP-06 | Cross-platform checksum comparison | Matching | PASS |
| BKP-07 | Health file restoration | Successful | PASS |
| BKP-08 | Restored file comparison | Identical | PASS |
| BKP-09 | Full disaster recovery | Not tested | PENDING |

The backup was stored outside the Git repository and
transferred to Windows to protect against loss of the VM.

Restoration was tested in a separate directory without
overwriting the working server configuration.

## 12. Post-Reboot Validation

The server successfully resumed operation after reboot.

Verified results included:

- Successful remote SSH access.
- Operational Nginx service.
- Active automated monitoring timer.
- Preserved monitoring journal records.
- Five successful automated integration tests.
- Zero failed systemd units.
- Retained restricted firewall rules.

## 13. Limitations

The following limitations remain:

- Negative firewall testing requires a separate
  unauthorised source.
- Full disaster recovery has not been tested.
- Automated tests depend on the live lab environment.
- Isolated unit tests have not been implemented.
- Deployment on a completely fresh VM has not been
  independently verified.
- The exact cause of the earlier kernel freeze remains
  unconfirmed.
- The monitoring script records results locally without
  external alert notifications.

## 14. Conclusion

The implemented Linux lab successfully demonstrated
secure remote administration, private networking,
web server deployment, restricted firewall access,
automated health monitoring, incident detection,
service recovery and backup integrity verification.

All five automated integration tests passed before
and after reboot.

The recorded results support the functionality of the
implemented lab within the documented testing scope.
