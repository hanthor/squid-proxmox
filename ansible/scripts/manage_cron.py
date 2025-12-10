#!/usr/bin/env python3
import subprocess
import os
import sys
import re

def get_just_recipes():
    try:
        output = subprocess.check_output(["just", "--list"], text=True)
        recipes = []
        for line in output.splitlines():
            line = line.strip()
            if line.startswith("Available recipes:") or not line:
                continue
            # Parse "recipe_name    # Description"
            parts = re.split(r'\s{2,}', line, maxsplit=1)
            name = parts[0].split(' ')[0] # Handle scenarios where just output might align differently
            desc = parts[1] if len(parts) > 1 else ""
            # Filter out utility recipes if desired, but user might want them
            if name not in ['default', 'deps']:
                recipes.append((name, desc))
        return recipes
    except Exception as e:
        print(f"Error getting recipes: {e}")
        return []

def get_current_crontab():
    try:
        return subprocess.check_output(["crontab", "-l"], text=True, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        return "" # No crontab for user

def write_crontab(content):
    process = subprocess.Popen(["crontab", "-"], stdin=subprocess.PIPE, text=True)
    process.communicate(content)
    if process.returncode != 0:
        print("Failed to update crontab")
    else:
        print("Crontab updated successfully.")

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main():
    clear_screen()
    print("=== Justfile Cron Job Manager ===")
    
    recipes = get_just_recipes()
    if not recipes:
        print("No recipes found or just executable missing.")
        return

    print("\nSelect a recipe to schedule:")
    for idx, (name, desc) in enumerate(recipes):
        print(f"{idx + 1}. {name.ljust(15)} {desc}")

    try:
        choice = int(input("\nEnter number (0 to exit): "))
        if choice == 0:
            return
        if choice < 1 or choice > len(recipes):
            print("Invalid selection.")
            return
    except ValueError:
        print("Invalid input.")
        return

    selected_recipe = recipes[choice - 1][0]
    
    print(f"\nScheduling recipe: {selected_recipe}")
    print("Select Schedule:")
    print("1. Daily @ Midnight (0 0 * * *)")
    print("2. Daily @ Noon (0 12 * * *)")
    print("3. Hourly (0 * * * *)")
    print("4. Every 15 Minutes (*/15 * * * *)")
    print("5. Custom Cron Expression")

    try:
        sched_choice = int(input("\nEnter number: "))
        cron_expr = ""
        if sched_choice == 1:
            cron_expr = "0 0 * * *"
        elif sched_choice == 2:
            cron_expr = "0 12 * * *"
        elif sched_choice == 3:
            cron_expr = "0 * * * *"
        elif sched_choice == 4:
            cron_expr = "*/15 * * * *"
        elif sched_choice == 5:
            cron_expr = input("Enter cron expression (e.g. '30 4 * * 1'): ").strip()
        else:
            print("Invalid selection.")
            return
    except ValueError:
        print("Invalid input.")
        return

    cwd = os.getcwd()
    just_path = subprocess.check_output(["which", "just"], text=True).strip()
    log_file = os.path.join(cwd, "ansible", f"cron_{selected_recipe}.log")
    
    # Construct command
    cmd = f"cd {cwd} && {just_path} {selected_recipe} >> {log_file} 2>&1"
    new_cron_line = f"{cron_expr} {cmd} # Justfile: {selected_recipe}"
    
    print(f"\nGenerated Cron Job:\n{new_cron_line}")
    confirm = input("Add to crontab? (y/n): ").lower()
    
    if confirm == 'y':
        current_cron = get_current_crontab()
        # Append new line
        if current_cron and not current_cron.endswith("\n"):
            current_cron += "\n"
        new_cron = current_cron + new_cron_line + "\n"
        write_crontab(new_cron)
        print(f"Added. Logs will be written to {log_file}")
    else:
        print("Cancelled.")

if __name__ == "__main__":
    main()
