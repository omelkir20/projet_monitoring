from flask import Flask, render_template
import sqlite3
import pandas as pd
import os

app = Flask(__name__)

DB = os.path.join('..','db','incidents.db')

@app.route('/')
def index():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM incidents", conn)
    conn.close()
    
    # statistiques simples
    incidents_count = df['type'].value_counts().to_dict()
    
    html = "<h1>Dashboard de Surveillance</h1>"
    html += "<h2>Incidents par type</h2><ul>"
    for k,v in incidents_count.items():
        html += f"<li>{k} : {v}</li>"
    html += "</ul>"
    return html

if __name__ == "__main__":
    app.run(debug=True)
