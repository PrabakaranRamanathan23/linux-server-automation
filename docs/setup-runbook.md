
# Installation and Configuration Runbook

## 1. Purpose

This runbook documents the deployment, configuration,
security hardening and maintenance of the Linux Server
Administration and Automation Lab.

## 2. Lab Environment

### Host Machine

- Operating system: Windows 11
- Processor: AMD Ryzen 5 4600H
- Memory: 16 GB RAM
- Hypervisor: Oracle VirtualBox

### Virtual Machine

- VM name: Linux-Lab-01
- Hostname: linux-lab-01
- Operating system: Ubuntu Server 24.04.5 LTS
- Architecture: x86_64
- Virtual CPUs: 2
- Allocated memory: 4 GB
- Virtual disk: 30 GB
- Storage management: LVM
- Administrator: labadmin

## 3. Ubuntu Installation

1. Install Oracle VirtualBox.
2. Download the Ubuntu Server 24.04 LTS ISO.
3. Create a virtual machine with the resources listed above.
4. Attach the Ubuntu installation ISO.
5. Install Ubuntu Server using the guided installation.
6. Create a non-root administrative account.
7. Restart the virtual machine.

Update installed packages:

    sudo apt update
    sudo apt upgrade

Verify system health:

    sudo dpkg --audit
    systemctl --failed

Create a clean baseline VirtualBox snapshot.

## 4. Network Configuration

Configure two VirtualBox network adapters:

- Adapter 1: NAT
- Adapter 2: Host-only Adapter

The host-only network uses:

- Windows host: 192.168.56.1
- Ubuntu server: 192.168.56.10
- Subnet: 192.168.56.0/24
- DHCP: Disabled on the host-only network

Retain DHCP on the NAT interface.

Inspect Linux interfaces:

    ip -br addr
    ip route

Install the provided Netplan configuration:

    sudo cp config/60-host-only.yaml /etc/netplan/
    sudo chmod 600 /etc/netplan/60-host-only.yaml
    sudo netplan generate
    sudo netplan try

Accept the configuration after successful validation.

Test connectivity from Ubuntu:

    ping -c 4 192.168.56.1

Test connectivity from Windows PowerShell:

    ping 192.168.56.10

Verify DNS and repository access:

    getent hosts archive.ubuntu.com
    sudo apt update

## 5. OpenSSH Deployment

Install and enable OpenSSH:

    sudo apt install openssh-server
    sudo systemctl enable --now ssh
    systemctl status ssh --no-pager

Verify the server host key fingerprint locally:

    sudo ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub

Compare the fingerprint during the first SSH connection.

Connect from Windows PowerShell:

    ssh labadmin@192.168.56.10

## 6. SSH Key Authentication

Generate an ED25519 key pair on Windows PowerShell:

    ssh-keygen -t ed25519 -C "linux-server-lab" -f "$HOME\.ssh\linux_lab_ed25519"

Protect the private key using a strong passphrase.

Transfer the public key from Windows PowerShell:

    Get-Content "$HOME\.ssh\linux_lab_ed25519.pub" | ssh labadmin@192.168.56.10 'umask 077; mkdir -p $HOME/.ssh; cat >> $HOME/.ssh/authorized_keys'

Configure permissions inside Ubuntu:

    chmod 700 "$HOME/.ssh"
    chmod 600 "$HOME/.ssh/authorized_keys"

Test key-based authentication from Windows:

    ssh -i "$HOME\.ssh\linux_lab_ed25519" -o IdentitiesOnly=yes -o PreferredAuthentications=publickey labadmin@192.168.56.10

Verify authentication logs inside Ubuntu:

    sudo journalctl -u ssh -n 30 --no-pager

Confirm that public-key authentication succeeds before
disabling password-based SSH authentication.

## 7. SSH Security Hardening

Keep an existing SSH session and the VirtualBox console open.

Install the provided hardening configuration:

    sudo cp config/00-lab-hardening.conf /etc/ssh/sshd_config.d/

Validate configuration:

    sudo sshd -t

Inspect effective settings:

    sudo sshd -T

Confirm that:

- Root SSH login is disabled.
- Password authentication is disabled.
- Public-key authentication is enabled.
- Keyboard-interactive authentication is disabled.
- SSH access is restricted to labadmin.

Reload SSH:

    sudo systemctl reload ssh

Test a new key-based connection.

Test password-only authentication from Windows:

    ssh -o PubkeyAuthentication=no -o PreferredAuthentications=password labadmin@192.168.56.10

Expected result: Permission denied (publickey).

## 8. Nginx Web Server Deployment

Install Nginx:

    sudo apt install nginx
    sudo systemctl enable --now nginx

Deploy the provided website:

    sudo cp website/index.html /var/www/html/
    sudo cp website/health /var/www/html/

Validate Nginx configuration:

    sudo nginx -t

Verify HTTP availability:

    curl -I http://127.0.0.1
    curl -i http://127.0.0.1/health

Access the website from the Windows host:

    http://192.168.56.10

Inspect access logs:

    sudo tail -n 10 /var/log/nginx/access.log

## 9. Firewall Configuration

Inspect existing firewall rules before making changes.

    sudo ufw status verbose
    sudo ufw show added

Configure default policies:

    sudo ufw default deny incoming
    sudo ufw default allow outgoing

Allow SSH from the Windows host:

    sudo ufw allow in on enp0s8 from 192.168.56.1 to 192.168.56.10 port 22 proto tcp

Allow HTTP from the Windows host:

    sudo ufw allow in on enp0s8 from 192.168.56.1 to 192.168.56.10 port 80 proto tcp

Verify configured rules:

    sudo ufw show added

Keep the local recovery console available before enabling UFW.

    sudo ufw enable
    sudo ufw status verbose

Confirm IPv6 firewall support:

    grep '^IPV6=' /etc/default/ufw

Test SSH and HTTP connectivity from Windows:

    Test-NetConnection 192.168.56.10 -Port 22
    Test-NetConnection 192.168.56.10 -Port 80

## 10. Security Patch Management

Refresh package information:

    sudo apt update
    apt list --upgradable

Install available updates:

    sudo apt upgrade

Verify package and service health:

    sudo dpkg --audit
    systemctl --failed
    systemctl is-active ssh nginx

Two package updates were deferred due to Ubuntu's
phased update mechanism during the recorded lab exercise.
They were not forcibly installed.

## 11. Python Health Monitoring

Install Python if required:

    sudo apt install python3

Navigate to the project directory:

    cd "$HOME/linux-server-automation"

Validate Python syntax:

    python3 -m py_compile scripts/healthcheck.py

Execute the monitoring script:

    python3 scripts/healthcheck.py
    echo $?

Default monitoring configuration:

- Disk warning threshold: 80%
- Disk critical threshold: 90%
- Service: nginx
- HTTP endpoint: http://127.0.0.1/health

Exit codes:

- 0: PASS
- 1: WARN
- 2: FAIL or invalid command-line arguments

## 12. Automated Monitoring

Prepare persistent journal storage:

    sudo mkdir -p /var/log/journal
    sudo systemd-tmpfiles --create --prefix /var/log/journal
    sudo journalctl --flush

Install systemd configuration files:

    sudo cp config/healthcheck.service /etc/systemd/system/
    sudo cp config/healthcheck.timer /etc/systemd/system/

Validate unit configuration:

    sudo systemd-analyze verify /etc/systemd/system/healthcheck.service /etc/systemd/system/healthcheck.timer

Reload systemd:

    sudo systemctl daemon-reload

Test the monitoring service:

    sudo systemctl start healthcheck.service

Review monitoring logs:

    sudo journalctl -u healthcheck.service -n 40 --no-pager

Enable scheduled monitoring:

    sudo systemctl enable --now healthcheck.timer

Verify the schedule:

    systemctl list-timers --all healthcheck.timer

Monitoring executes every five minutes as the non-root
labadmin account.

The provided service file assumes the project is located
under /home/labadmin/linux-server-automation.

Adapt the paths and user account if deploying elsewhere.

## 13. Automated Testing

Run the integration test suite:

    python3 -m unittest discover -s tests -v

The tests require an active Nginx service, a functioning
health endpoint, disk usage within the expected test range,
and an unused local TCP port 9999.

Recorded result: All five tests passed.

## 14. Incident Recovery

Check Nginx status:

    systemctl status nginx --no-pager

Inspect service logs:

    sudo journalctl -u nginx -n 30 --no-pager

Start the service if it has stopped:

    sudo systemctl start nginx

Verify recovery:

    python3 scripts/healthcheck.py
    echo $?

Expected healthy result: PASS and exit code 0.

The monitoring script does not automatically restart services.

## 15. Configuration Backup

Store configuration backups outside the Git repository.

Back up relevant server configuration files, website files
and project source files using tar and gzip.

Verify archive integrity:

    gzip -t "$HOME/lab-backups/server-config.tar.gz"

Generate and verify a SHA256 checksum:

    cd "$HOME/lab-backups"
    sha256sum server-config.tar.gz > server-config.sha256
    sha256sum -c server-config.sha256

Transfer the backup to a separate host using SCP.

Test restoration in a separate directory before replacing
any live configuration.

Individual health endpoint file restoration was successfully
verified using a byte-for-byte comparison.

Full disaster recovery has not been tested.

## 16. Routine Maintenance

- Review available security updates.
- Monitor disk utilisation.
- Review SSH authentication logs.
- Review Nginx access and error logs.
- Verify firewall rules.
- Verify scheduled monitoring execution.
- Maintain independent configuration backups.
- Test recovery procedures periodically.

## 17. Final Verification

    ip -br addr
    ip route
    systemctl is-active ssh nginx healthcheck.timer
    sudo ufw status verbose
    systemctl --failed
    python3 scripts/healthcheck.py

Expected healthy state:

- Private network reachable.
- SSH key authentication operational.
- Nginx active.
- UFW active with restricted inbound access.
- Health monitoring timer active.
- Monitoring result PASS.
- No failed systemd units during normal operation.

## 18. Deployment Limitations

This runbook is designed for an isolated educational lab.

Interface names, usernames, IP addresses and installation
paths must be reviewed before deployment on another system.

Negative firewall testing from a separate unauthorised host,
isolated unit testing and full disaster recovery remain
outstanding.
