
# Network Architecture

## Overview

The Linux Server Administration and Automation Lab uses
a dual-adapter virtual network architecture to separate
outbound internet connectivity from private administration.

## Architecture Diagram

```mermaid
flowchart TD
    INTERNET[Internet]
    NAT[VirtualBox NAT Gateway<br/>10.0.2.2]
    HOST[Windows 11 Administration Host<br/>192.168.56.1]

    INTERNET --- NAT

    subgraph VM[Ubuntu Server - linux-lab-01]
        NIC1[enp0s3 - NAT<br/>10.0.2.15/24]
        NIC2[enp0s8 - Host-only<br/>192.168.56.10/24]
        FW[UFW Firewall]
        SSH[OpenSSH - TCP 22]
        WEB[Nginx - TCP 80]
        TIMER[Systemd Timer - Every 5 Minutes]
        PY[Python Health Monitor]
        DISK[Disk Utilisation]
        SERVICE[Service Status]
        HTTP[HTTP Health Endpoint]
        LOG[Persistent System Journal]

        NIC2 --> FW
        FW --> SSH
        FW --> WEB
        TIMER --> PY
        PY --> DISK
        PY --> SERVICE
        PY --> HTTP
        HTTP --> WEB
        PY --> LOG
    end

    NIC1 --- NAT
    HOST -->|Private SSH and HTTP| NIC2
```

## Network Configuration

| Component | Configuration |
|---|---|
| Hypervisor | Oracle VirtualBox |
| Guest OS | Ubuntu Server 24.04 LTS |
| Host OS | Windows 11 |
| NAT interface | enp0s3 |
| NAT IP address | 10.0.2.15/24 |
| Default gateway | 10.0.2.2 |
| Host-only interface | enp0s8 |
| Static server IP | 192.168.56.10/24 |
| Windows host IP | 192.168.56.1 |
| Private subnet | 192.168.56.0/24 |
| Subnet mask | 255.255.255.0 |
| Host-only DHCP | Disabled |

## Network Security Policy

| Source | Destination | Port | Policy |
|---|---|---|---|
| Windows lab host | Ubuntu private IP | TCP 22 | Allow |
| Windows lab host | Ubuntu private IP | TCP 80 | Allow |
| Other unsolicited inbound traffic | Ubuntu | Any | Default deny |
| Ubuntu | External repositories | Required outbound ports | Allow |

## Security Design Decisions

- NAT provides outbound internet connectivity.
- Host-only networking provides private administrative access.
- No public port forwarding or bridged networking is required.
- SSH authentication uses ED25519 keys.
- Password authentication and direct root SSH login are disabled.
- UFW restricts SSH and HTTP access to the Windows lab host.
- Automated monitoring runs without root privileges.
- The health monitor checks the local HTTP endpoint.

## Validation

Bidirectional connectivity between Windows and Ubuntu
was successfully tested with zero packet loss.

SSH and HTTP connectivity were verified from the Windows host.

The private network and monitoring system remained operational
following a server reboot.

Negative firewall testing from a separate unauthorised host
has not yet been performed.
