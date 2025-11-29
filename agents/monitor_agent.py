#!/usr/bin/env python3
import psutil, subprocess, time, json, os
from datetime import datetime
import sqlite3

DB = os.path.join(os.path.dirname(__file__), '..', 'db', 'incidents.db')

LOG = os.path.join(os.path.dirname(__file__), '..', 'logs', 'monitor.log')

SERVICES = ['nginx', 'mysql', 'ssh']
THRESHOLDS = {
    'cpu_percent': 80,
    'mem_percent': 85,
    'disk_percent': 90
}

def log_entry(entry):
    entry['timestamp'] = datetime.now().isoformat()
    
    # log JSON
    with open(LOG, 'a') as f:
        f.write(json.dumps(entry) + "\n")
    
    # log SQLite
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT INTO incidents (timestamp,type,target,action,details) VALUES (?,?,?,?,?)",
              (entry['timestamp'], entry.get('type'), entry.get('target'), entry.get('action'), entry.get('details')))
    conn.commit()
    conn.close()
def check_services():
    for svc in SERVICES:
        res = subprocess.run(['systemctl', 'is-active', svc], capture_output=True, text=True)
        status = res.stdout.strip()
        if status != 'active':
            log_entry({
                'type': 'service_down',
                'target': svc,
                'details': status,
                'action': 'restart_attempt'
            })
            # tentative de redémarrage
            subprocess.run(['sudo', 'systemctl', 'restart', svc])
            res2 = subprocess.run(['systemctl', 'is-active', svc], capture_output=True, text=True)
            new_status = res2.stdout.strip()
            log_entry({
                'type': 'service_restart_result',
                'target': svc,
                'details': new_status,
                'action': 'restart_result'
            })

def check_resources():
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent

    if cpu > THRESHOLDS['cpu_percent']:
        log_entry({'type': 'cpu_high', 'details': f'{cpu}%', 'action': 'none'})
    if mem > THRESHOLDS['mem_percent']:
        log_entry({'type': 'mem_high', 'details': f'{mem}%', 'action': 'none'})
    if disk > THRESHOLDS['disk_percent']:
        log_entry({'type': 'disk_high', 'details': f'{disk}%', 'action': 'cleanup_tmp'})
def main_loop(interval_minutes=5):
    while True:
        try:
            print(">>> Vérification des services et ressources...")
            check_services()
            check_resources()
            print(f"✓ Vérification terminée, prochaine vérification dans {interval_minutes} minute(s)")
        except Exception as e:
            log_entry({'type': 'error', 'details': str(e), 'action': 'none'})
            print(f"Erreur: {e}")
        time.sleep(interval_minutes * 60)

if __name__ == "__main__":
    main_loop(1)  # pour tester toutes les 1 minute
