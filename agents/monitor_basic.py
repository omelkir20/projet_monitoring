#!/usr/bin/env python3
import psutil
import subprocess
from datetime import datetime

def check_services():
    services = ['nginx', 'mysql', 'ssh']
    for svc in services:
        res = subprocess.run(['systemctl', 'is-active', svc], capture_output=True, text=True)
        status = res.stdout.strip()
        print(f"[{datetime.now()}] SERVICE {svc} : {status}")

def check_resources():
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent

    print(f"[{datetime.now()}] CPU : {cpu}% | RAM : {mem}% | DISK : {disk}%")

if __name__ == "__main__":
    check_services()
    check_resources()
