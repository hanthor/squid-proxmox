# This is quickly becoming my personal infrastructure repo playbook thing


# Proxmox Squid Proxy & Container Mirror

This Ansible project automates the deployment of a caching proxy (Squid) and a container registry mirror (Docker, GHCR, Quay) on a Proxmox LXC container. It also configures remote clients (Fedora/Debian/Ubuntu) to use these services and establishes an SSH mesh between all nodes.

## Features

*   **Caching Proxy**: Squid with HTTPS support (via self-signed CA) to cache package manager downloads (`dnf`, `apt`).
*   **Container Mirror**: Pull-through cache for `docker.io`, `ghcr.io`, and `quay.io` to speed up builds and reduce bandwidth.
*   **Network Awareness**: Client configuration script that automatically enables/disables proxy settings based on the connected network (SSID/Subnet).
*   **SSH Mesh**: Automatically exchanges SSH keys between all managed hosts for seamless connectivity.
*   **Tailscale Integration**: (Optional) Ready for `artis3n.tailscale` integration.

## Prerequisites

*   Proxmox VE Host accessible via SSH.
*   Ansible installed on your control machine.
*   A user with `sudo` privileges on all target hosts.

## Setup

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/squid-proxmox.git
    cd squid-proxmox
    ```

2.  **Configure Inventory & Variables**:
    *   Copy the example configuration files:
        ```bash
        cp ansible/inventory.yml.example ansible/inventory.yml
        cp ansible/group_vars/all.yml.example ansible/group_vars/all.yml
        ```
    *   Edit `ansible/inventory.yml` with your Proxmox node details and client IPs.
    *   Edit `ansible/group_vars/all.yml` to set your desired IPs, ports, and trusted Wi-Fi SSIDs.

3.  **Run the Playbook**:
    ```bash
    cd ansible
    ansible-playbook playbook.yml
    ```

## Verification

To run verification checks (DNS resolution, Proxy connectivity, Container pull tests) on specific hosts:

```bash
# Verify everything
ansible-playbook playbook.yml --tags verify

# Verify specific components
ansible-playbook playbook.yml --tags dns,verify
ansible-playbook playbook.yml --tags mirrors,verify
```

## License

MIT
