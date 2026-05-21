#!/bin/bash
cd /root/chatv1
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "✅ Installed. Edit .env then run: source venv/bin/activate && python main.py"
