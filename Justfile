# Justfile for Squid-Proxmox Homelab

set shell := ["bash", "-c"]

# Show available recipes
default:
    @just --list

# Install Ansible dependencies and collections
deps:
    ansible-galaxy install -r ansible/requirements.yml

# Bootstrap Development Environment (tools)
bootstrap:
    @scripts/bootstrap_dev.sh

# Provision everything (LXC, Services, Clients, Mesh)
all:
    cd ansible && ansible-playbook playbook.yml

# Provision only the Proxmox LXC container
lxc:
    cd ansible && ansible-playbook playbook.yml --tags provision_lxc

# Deploy Everything (Update facts + Provision All)
deploy: facts all

# Deploy/Update Services (Squid, Technitium, Mirrors)
services:
    cd ansible && ansible-playbook playbook.yml --tags services,podman_host

# Deploy Quadlets (alias for services)
quadlets: services

# Configure Remote Clients (Laptop, Desktop)
clients:
    cd ansible && ansible-playbook playbook.yml --tags host_config

# Setup SSH Mesh (Tailscale/Hosts)
mesh:
    cd ansible && ansible-playbook playbook.yml --tags ssh_mesh

# Run Verification Tests
verify:
    cd ansible && ansible-playbook playbook.yml --tags verify

# Run Verification Tests (Verbose)
verify-v:
    cd ansible && ansible-playbook playbook.yml --tags verify -v

# Update Hostnames (if changed in inventory)
hostname:
    cd ansible && ansible-playbook playbook.yml --tags hostname

# Quick-update Proxy Policy (allow unsigned)
policy:
    cd ansible && ansible-playbook playbook.yml --tags mirrors

# Update inventory.yml with system facts (OS, Kernel, CPU, RAM)
facts:
    cd ansible && ansible-playbook update_inventory.yml

# Manage Cron Jobs
cron:
    @python3 ansible/scripts/manage_cron.py

# Lint Ansible files
lint:
    ansible-lint ansible/*.yml
    just fmt --check
