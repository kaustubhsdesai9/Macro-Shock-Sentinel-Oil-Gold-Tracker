#!/bin/bash

# Define paths
SCRIPT_PATH="/Volumes/sardesai /Data Projects /Oil and Gold Price Dashboard 2026 /run_sentinel.sh"
LOG_PATH="/Volumes/sardesai /Data Projects /Oil and Gold Price Dashboard 2026 /Macro-Shock Sentinel/cron_fail.log"

# The cron job expression (Daily at 9:00 AM)
CRON_JOB="0 9 * * * \"$SCRIPT_PATH\" >> \"$LOG_PATH\" 2>&1"

echo "Configuring the automated schedule for Macro-Shock Sentinel..."

# 1. Make the run script executable
chmod +x "$SCRIPT_PATH"
echo "✅ Granted execute permissions to run_sentinel.sh"

# 2. Add to crontab if it doesn't already exist
# We suppress the 'no crontab for user' error message
if crontab -l 2>/dev/null | grep -F "$SCRIPT_PATH" > /dev/null; then
    echo "⚠️  The cron job schedule is already set up!"
else
    # Append the new cron job to the existing crontab
    (crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -
    echo "✅ Successfully added the daily 9:00 AM schedule to your task scheduler!"
fi
