#!/usr/bin/env python3
import sys
import json
import re

def update_inventory(inventory_path, facts_file):
    with open(inventory_path, 'r') as f:
        lines = f.readlines()

    with open(facts_file, 'r') as f:
        facts_map = json.load(f)

    new_lines = []
    current_host = None
    # Indentation of the current host block
    host_indent = ""
    
    # Regex to detect host definition: spaces + hostname + ":"
    host_pattern = re.compile(r'^(\s+)([\w\-]+):$')
    
    # keys to update
    keys_to_manage = ['system_os', 'system_kernel', 'system_ram', 'system_cpu', 'system_model', 'system_hostname']

    skip_next_lines = 0

    for i, line in enumerate(lines):
        if skip_next_lines > 0:
            skip_next_lines -= 1
            # Check if this line was one of our managed keys we just wrote
            # If so, we skip it (it was overwritten)
            # But wait, we are rewriting the whole file.
            # We just need to detect if *existing* lines are the ones we want to replace.
            continue

        match = host_pattern.match(line)
        if match:
             current_indent = match.group(1)
             hostname = match.group(2)
             
             # Heuristic: Check if this is likely a host under 'hosts:'
             # Usually hosts are indented 6-8 spaces
             if len(current_indent) >= 6: 
                 current_host = hostname
                 host_indent = current_indent
             else:
                 current_host = None

             new_lines.append(line)
             
             if current_host and current_host in facts_map:
                 facts = facts_map[current_host]
                 # We are inside a host block. We should insert/update our keys here.
                 # But we need to check if they already exist in subsequent lines to replace them?
                 # Or just append them now and skip them later?
                 # Easier: Append them now using a special marker, then clean up duplicates?
                 # No, better:
                 # 1. Output the host line.
                 # 2. Output our managed keys immediately.
                 # 3. logic to skip existing keys in input for this host.
                 
                 indent = host_indent + "  "
                 
                 # Prepare the lines we WANT
                 desired_model = facts.get('product_name', 'Unknown')
                 desired_os = f"{facts.get('distribution', 'Unknown')} {facts.get('distribution_version', '')}".strip()
                 desired_kernel = facts.get('kernel', 'Unknown')
                 desired_ram = f"{facts.get('memtotal_mb', 0)} MB"
                 desired_cpu = f"{facts.get('processor', 'Unknown')} ({facts.get('vcpus', 0)} vCPUs)"
                 desired_hostname = facts.get('hostname', 'Unknown')

                 new_lines.append(f"{indent}system_model: \"{desired_model}\"\n")
                 new_lines.append(f"{indent}system_os: \"{desired_os}\"\n")
                 new_lines.append(f"{indent}system_kernel: \"{desired_kernel}\"\n")
                 new_lines.append(f"{indent}system_ram: \"{desired_ram}\"\n")
                 new_lines.append(f"{indent}system_cpu: \"{desired_cpu}\"\n")
                 new_lines.append(f"{indent}system_hostname: \"{desired_hostname}\"\n")
                 
                 continue
             
             # If it matched the pattern but wasn't a target host (e.g. group name), 
             # we still processed it, so we should skip the duplicate append at the bottom.
             continue
        
        # If we are inside a host block, check if this line defines one of our managed keys
        if current_host:
             # Check if this line starts with any of our keys
             is_managed_key = False
             stripped = line.strip()
             for key in keys_to_manage:
                 if stripped.startswith(f"{key}:"):
                     is_managed_key = True
                     break
             
             if is_managed_key:
                 # Skip it, we already wrote the updated version
                 continue
             
             # Check if we've exited the host block (dedent)
             # If line is less indented than host, we are out.
             # but empty lines define nothing.
             if line.strip() and not line.startswith("#"):
                 current_line_indent = len(line) - len(line.lstrip())
                 if current_line_indent <= len(host_indent):
                     current_host = None

        new_lines.append(line)

    with open(inventory_path, 'w') as f:
        f.writelines(new_lines)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: update_inventory.py <inventory_path> <facts_json_file>")
        sys.exit(1)
    
    update_inventory(sys.argv[1], sys.argv[2])
