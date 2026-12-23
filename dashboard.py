"""
WindControlBot - Web Dashboard Module
Runs a lightweight Flask server to monitor bot statistics.
Features a retro graphical user interface.
"""

import json
import os
import threading
from flask import Flask, render_template_string, jsonify

app = Flask(__name__)
DATA_FILE = "bot_data.json"

# HTML Template utilizing classic Win95 CSS and JS window dragging logic
WIN95_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WindControl 4.0 - Control Panel</title>
    <style>
        @font-face {
            font-family: 'MS Sans Serif';
            src: local('MS Sans Serif'), local('Tahoma');
        }
        body {
            background-color: #008080; /* Classic Teal Desktop */
            font-family: 'MS Sans Serif', Tahoma, sans-serif;
            margin: 0;
            padding: 0;
            overflow: hidden;
            color: #000;
        }
        .window {
            position: absolute;
            top: 50px;
            left: 50px;
            width: 450px;
            background-color: #c0c0c0;
            border-top: 2px solid #fff;
            border-left: 2px solid #fff;
            border-right: 2px solid #000;
            border-bottom: 2px solid #000;
            box-shadow: 2px 2px 0px #808080 inset, -2px -2px 0px #dfdfdf inset;
        }
        .title-bar {
            background: linear-gradient(90deg, #000080, #1084d0);
            padding: 3px 5px;
            color: white;
            font-weight: bold;
            display: flex;
            justify-content: space-between;
            align-items: center;
            cursor: move;
        }
        .title-bar-text { font-size: 14px; letter-spacing: 1px; }
        .title-bar-controls button {
            background-color: #c0c0c0;
            border-top: 1px solid #fff;
            border-left: 1px solid #fff;
            border-right: 1px solid #000;
            border-bottom: 1px solid #000;
            font-weight: bold;
            width: 20px;
            height: 20px;
            cursor: pointer;
            font-size: 12px;
            padding: 0;
        }
        .title-bar-controls button:active {
            border-top: 1px solid #000;
            border-left: 1px solid #000;
            border-right: 1px solid #fff;
            border-bottom: 1px solid #fff;
        }
        .window-body { padding: 15px; font-size: 13px; }
        .status-box {
            background-color: #fff;
            border-top: 2px solid #808080;
            border-left: 2px solid #808080;
            border-right: 2px solid #fff;
            border-bottom: 2px solid #fff;
            padding: 10px;
            margin-bottom: 15px;
            min-height: 120px;
        }
        .footer-bar {
            position: absolute;
            bottom: 0;
            width: 100%;
            height: 35px;
            background-color: #c0c0c0;
            border-top: 2px solid #fff;
            display: flex;
            align-items: center;
            padding-left: 5px;
        }
        .start-button {
            background-color: #c0c0c0;
            border-top: 2px solid #fff;
            border-left: 2px solid #fff;
            border-right: 2px solid #000;
            border-bottom: 2px solid #000;
            padding: 4px 8px;
            font-weight: bold;
            cursor: pointer;
            display: flex;
            align-items: center;
        }
        .start-button img { width: 16px; margin-right: 5px; }
        
        table { width: 100%; border-collapse: collapse; }
        td { padding: 3px 0; border-bottom: 1px dashed #ccc; }
        td:first-child { font-weight: bold; width: 60%; }
        
        .refresh-btn {
            padding: 5px 15px;
            background-color: #c0c0c0;
            border-top: 2px solid #fff;
            border-left: 2px solid #fff;
            border-right: 2px solid #000;
            border-bottom: 2px solid #000;
            cursor: pointer;
            font-family: inherit;
        }
        .refresh-btn:active {
            border-top: 2px solid #000;
            border-left: 2px solid #000;
            border-right: 2px solid #fff;
            border-bottom: 2px solid #fff;
        }
    </style>
</head>
<body>

    <!-- Main Application Window -->
    <div class="window" id="appWindow">
        <div class="title-bar" id="titleBar">
            <div class="title-bar-text">⚙️ WindControlBot - Diagnostics.exe</div>
            <div class="title-bar-controls">
                <button aria-label="Minimize">_</button>
                <button aria-label="Maximize">□</button>
                <button aria-label="Close">X</button>
            </div>
        </div>
        <div class="window-body">
            <p>System Monitor initialized. Polling bot_data.json...</p>
            
            <div class="status-box">
                <table>
                    <tbody>
                        <tr><td>Commands Executed:</td><td id="cmds">Loading...</td></tr>
                        <tr><td>Songs Played:</td><td id="songs">Loading...</td></tr>
                        <tr><td>Active Guilds:</td><td id="guilds">Loading...</td></tr>
                        <tr><td>Registered Users (Eco):</td><td id="users">Loading...</td></tr>
                        <tr><td>System Status:</td><td style="color: green; font-weight: bold;">ONLINE</td></tr>
                    </tbody>
                </table>
            </div>
            
            <div style="text-align: right;">
                <button class="refresh-btn" onclick="fetchData()">Refresh Data</button>
            </div>
        </div>
    </div>

    <!-- Taskbar -->
    <div class="footer-bar">
        <div class="start-button">
            <span>Start</span>
        </div>
    </div>

    <script>
        // Make the window draggable
        const dragElement = (elmnt) => {
            let pos1 = 0, pos2 = 0, pos3 = 0, pos4 = 0;
            const header = document.getElementById("titleBar");
            if (header) {
                header.onmousedown = dragMouseDown;
            } else {
                elmnt.onmousedown = dragMouseDown;
            }

            function dragMouseDown(e) {
                e = e || window.event;
                e.preventDefault();
                pos3 = e.clientX;
                pos4 = e.clientY;
                document.onmouseup = closeDragElement;
                document.onmousemove = elementDrag;
            }

            function elementDrag(e) {
                e = e || window.event;
                e.preventDefault();
                pos1 = pos3 - e.clientX;
                pos2 = pos4 - e.clientY;
                pos3 = e.clientX;
                pos4 = e.clientY;
                elmnt.style.top = (elmnt.offsetTop - pos2) + "px";
                elmnt.style.left = (elmnt.offsetLeft - pos1) + "px";
            }

            function closeDragElement() {
                document.onmouseup = null;
                document.onmousemove = null;
            }
        };

        dragElement(document.getElementById("appWindow"));

        // Fetch Data from Flask API
        async function fetchData() {
            try {
                const response = await fetch('/api/stats');
                const data = await response.json();
                
                document.getElementById('cmds').innerText = data.stats.commands_run || 0;
                document.getElementById('songs').innerText = data.stats.songs_played || 0;
                document.getElementById('guilds').innerText = Object.keys(data.guilds || {}).length;
                document.getElementById('users').innerText = Object.keys(data.users || {}).length;
            } catch (error) {
                console.error("Error fetching data: ", error);
            }
        }

        // Initial fetch and set interval for live updating
        fetchData();
        setInterval(fetchData, 5000); // Auto-refresh every 5 seconds
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    """Renders the retro Windows 95 dashboard interface."""
    return render_template_string(WIN95_TEMPLATE)

@app.route("/api/stats")
def get_stats():
    """Returns the current bot data as JSON for the dashboard to parse."""
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return jsonify({
                    "stats": data.get("stats", {}),
                    "guilds": data.get("guilds", {}),
                    "users": data.get("users", {})
                })
        else:
            return jsonify({"error": "Data file not found."}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def run_dashboard():
    """Entry point for the dashboard thread."""
    # Runs the Flask server on port 5000
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)

if __name__ == "__main__":
    print("Starting WindControl Web Dashboard on http://localhost:5000")
    run_dashboard()