
# Linux Server Administration & Automation

## Project Overview

A hands-on Linux infrastructure and security automation project
demonstrating secure server deployment, private networking,
system hardening, automated health monitoring, incident response,
and backup recovery.

The project implements an Ubuntu Server environment hosted in
Oracle VirtualBox and administered remotely from Windows 11.

## Project Objectives

- Deploy and administer a Linux server.
- Configure private network connectivity.
- Implement secure SSH authentication.
- Deploy and secure an Nginx web server.
- Automate infrastructure health monitoring using Python.
- Schedule automated monitoring using systemd.
- Test service failures and recovery procedures.
- Implement configuration backup and integrity verification.

## Technologies Used

| Technology | Purpose |
|---|---|
| Ubuntu Server 24.04 LTS | Linux operating system |
| Oracle VirtualBox | Virtualisation |
| Windows 11 | Administration host |
| Netplan | Network configuration |
| OpenSSH | Secure remote administration |
| Nginx | Web server |
| UFW | Network firewall |
| Python 3.12 | Health monitoring automation |
| Bash | Linux administration |
| systemd | Service management and scheduling |
| unittest | Automated integration testing |
| Git and GitHub | Version control and documentation |
| SHA256 | Backup integrity verification |

## Network Architecture

The lab uses two virtual network adapters:

- NAT for outbound internet access and package updates.
- Host-only networking for private server administration.

| Component | IP Address |
|---|---|
| Windows host | 192.168.56.1 |
| Ubuntu host-only interface | 192.168.56.10 |
| Ubuntu NAT interface | 10.0.2.15 |
| NAT gateway | 10.0.2.2 |

No public port forwarding or bridged networking is required.

## Security Implementation

- ED25519 SSH key-based authentication.
- Password-based SSH authentication disabled.
- Direct root SSH login disabled.
- SSH access restricted to the lab administrator.
- UFW default-deny incoming policy.
- SSH and HTTP restricted to the Windows lab host.
- Security patch management using APT.
- Restricted SSH file permissions.
- Non-root automated monitoring execution.

## Web Server Deployment

Nginx hosts a custom static website and a dedicated health
endpoint.

Health endpoint:

    http://127.0.0.1/health

Expected response:

    HTTP 200 OK
    OK

## Automated Health Monitoring

The Python monitoring script performs three checks:

1. Root filesystem disk utilisation.
2. Systemd service availability.
3. HTTP endpoint availability.

Features include:

- UTC timestamps.
- Configurable warning and critical thresholds.
- Configurable service name and HTTP URL.
- Network and subprocess timeouts.
- Exception handling.
- PASS, WARN and FAIL classifications.
- Overall health status and exit codes.

### Usage

    python3 scripts/healthcheck.py

Custom thresholds:

    python3 scripts/healthcheck.py --warn 80 --critical 90

Custom HTTP endpoint:

    python3 scripts/healthcheck.py --url http://127.0.0.1/health

Display available arguments:

    python3 scripts/healthcheck.py --help

### Exit Codes

| Code | Status | Meaning |
|---|---|---|
| 0 | PASS | All monitoring checks passed |
| 1 | WARN | Warning detected without failures |
| 2 | FAIL | Monitoring failure detected |

Invalid command-line arguments also return exit code 2.

## Automated Scheduling

A systemd timer executes the monitoring script every five minutes.

Monitoring output is recorded in the system journal.

View monitoring logs:

    sudo journalctl -u healthcheck.service --no-pager

View scheduled execution:

    systemctl list-timers --all healthcheck.timer

The monitoring service runs without root privileges.

## Testing and Validation

The monitoring system was tested using both manual incident
simulation and automated integration tests.

| Test Scenario | Observed Result |
|---|---|
| Healthy server | PASS |
| Simulated disk warning | WARN |
| Simulated critical disk threshold | FAIL |
| Unreachable HTTP endpoint | FAIL |
| Stopped Nginx service | Service and HTTP failures detected |
| Nginx recovery | PASS |
| Invalid threshold configuration | Rejected |
| Automated scheduled execution | Verified |
| Journal persistence after reboot | Verified |

Run the automated integration tests:

    python3 -m unittest discover -s tests -v

Recorded test results:

    Ran 5 tests in 0.574s
    OK

All five integration tests passed after reboot.

## Backup and Recovery

Server configuration files and project files were archived using
tar and gzip.

Backup validation included:

- Archive integrity verification.
- SHA256 checksum generation.
- Secure backup transfer using SCP.
- SHA256 comparison between Ubuntu and Windows.
- Individual file restoration.
- Byte-for-byte comparison of restored and original files.

The independent backup archive is excluded from this repository.

## Troubleshooting Experience

Several infrastructure issues were encountered and investigated:

- VirtualBox startup and driver installation failure.
- Disabled Windows host-only network adapter.
- Ubuntu kernel diagnostic trace and boot freeze.
- Linux terminal input echo malfunction.

Troubleshooting involved Windows driver logs, PowerShell,
PnPUtil, Linux journal logs and controlled configuration testing.

## Repository Structure

    linux-server-automation/
    ├── README.md
    ├── .gitignore
    ├── scripts/
    │   └── healthcheck.py
    ├── tests/
    │   └── test_healthcheck.py
    ├── config/
    │   ├── 00-lab-hardening.conf
    │   ├── 60-host-only.yaml
    │   ├── healthcheck.service
    │   └── healthcheck.timer
    ├── website/
    │   ├── index.html
    │   └── health
    ├── docs/
    └── evidence/

## Limitations and Future Improvements

- Current automated tests depend on the live lab environment.
- Isolated unit tests remain a future improvement.
- Full disaster recovery has not been tested.
- Negative firewall testing from a separate unauthorised host
  remains outstanding.
- The exact root cause of the intermittent kernel freeze
  remains unconfirmed.
- Monitoring currently records local results without external
  alert notifications.
- Service recovery is performed manually by the administrator.
- Configuration examples require adaptation to other systems.

## Skills Demonstrated

- Linux System Administration
- Network Security
- Infrastructure Security Hardening
- Secure Remote Administration
- Python Security Automation
- Service Monitoring
- Incident Detection and Recovery
- Log Analysis
- Backup Integrity Verification
- Automated Integration Testing
- Technical Documentation

## Disclaimer

This project was developed in a private virtualised lab for
educational and cybersecurity portfolio purposes.
