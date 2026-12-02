#!/usr/bin/env bash
# Linux/Mac ke liye one-click setup
set -e
python3 -m pip install -r requirements.txt
if [ ! -f .env ]; then
  cp .env.example .env
  echo
  echo ".env bana di gayi hai. Usay kholo aur PEXELS_API_KEY / ANTHROPIC_API_KEY bharo."
fi
echo
python3 doctor.py
