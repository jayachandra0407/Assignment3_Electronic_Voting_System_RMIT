#!/bin/bash
# backup_db.sh - Automated MySQL database backup script for votingdb
# Usage: ./backup_db.sh

BACKUP_DIR="/backups"
DATE=$(date +"%Y-%m-%d_%H-%M-%S")
BACKUP_FILE="$BACKUP_DIR/votingdb_backup_$DATE.sql"

mkdir -p "$BACKUP_DIR"

mysqldump -h db -u$MYSQL_USER -p$MYSQL_PASSWORD votingdb > "$BACKUP_FILE"

if [ $? -eq 0 ]; then
  echo "[Backup] Database backup successful: $BACKUP_FILE"
else
  echo "[Backup] Database backup failed!"
fi
