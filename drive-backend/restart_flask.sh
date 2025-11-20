#!/bin/bash

# Stop any running Flask app
echo "Stopping existing Flask app..."
pkill -f app.py || true

# Start Flask app again
echo "Starting Flask app..."
nohup python3 ~/drive-backend/app.py > ~/drive-backend/flask.log 2>&1 &

# Show last few lines of the log
sleep 2
tail -n 20 ~/drive-backend/flask.log

