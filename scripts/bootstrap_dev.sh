#!/bin/bash
set -e

# Bootstrap Development Environment
echo "Starting bootstrap..."

# Function to check if a command exists
command_exists() {
  command -v "$1" >/dev/null 2>&1
}

# Install Homebrew if missing (Linux/macOS)
if ! command_exists brew; then
  echo "Installing Homebrew..."
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  # Add to path for this session
  eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"
fi

# Ensure Brew is in path
if [ -d "/home/linuxbrew/.linuxbrew/bin" ]; then
    eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"
fi

# Install Core Tools via Brew
echo "Installing core tools..."
brew install ansible chezmoi just ansible-lint

# Install Flatpak (OS dependent)
if ! command_exists flatpak; then
    echo "Installing Flatpak..."
    if [ -f /etc/debian_version ]; then
        sudo apt-get update && sudo apt-get install -y flatpak
    elif [ -f /etc/fedora-release ]; then
        sudo dnf install -y flatpak
    else
        echo "Unsupported OS for automatic flatpak install. Please install manually."
    fi
fi

# Add Flathub repo
if command_exists flatpak; then
    flatpak remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
fi

echo "Bootstrap complete! You are ready to run 'just all'."
