#!/bin/bash

# Script to backup PostgreSQL database from Docker container to local filesystem.
#
# Usage:
#   run_backup_db_to_local.sh [-d APP_ROOT_DIR] [-e ENV_FILE]
#
# Arguments:
#   -d APP_ROOT_DIR: The root directory of the application. Defaults to repository root.
#   -e ENV_FILE: The environment file to load (e.g. dev.env, prod.env). Defaults to 'dev.env'.
#
# Required environment variables (from ENV_FILE):
#   - DB_NAME
#   - DB_USERNAME
#   - DB_CONTAINER_NAME

set -euo pipefail

command -v docker >/dev/null 2>&1 || { printf >&2 "Error: docker is required but not installed.\n"; exit 1; }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEFAULT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
APP_ROOT_DIR="$DEFAULT_ROOT"
ENV_FILE="dev.env"

while getopts "d:e:" opt; do
  case $opt in
    d)
      APP_ROOT_DIR=$OPTARG
      ;;
    e)
      ENV_FILE=$OPTARG
      ;;
    \?)
      printf >&2 "Invalid option: -%s\n" "$OPTARG"
      exit 1
      ;;
  esac
done

ENV_FILE_PATH="$APP_ROOT_DIR/$ENV_FILE"

REQUIRED_VARS=(
  DB_NAME
  DB_USERNAME
  DB_CONTAINER_NAME
)

# Load environment variables if not set
if [ -f "$ENV_FILE_PATH" ]; then
  while IFS='=' read -r var_name var_value || [ -n "$var_name" ]; do
    if [[ ! $var_name =~ ^# && -n $var_value && " ${REQUIRED_VARS[*]} " =~ " ${var_name} " ]]; then
      var_value=$(sed -e "s/^\(['\"]\)\(.*\)\1\$/\2/" <<< "$var_value")
      var_value=${var_value%%$'\r'}
      export "$var_name=$var_value"
    fi
  done < "$ENV_FILE_PATH"
else
  printf >&2 "Error: Environment file not found at %s\n" "$ENV_FILE_PATH"
  exit 1
fi

# Check if all required variables are set
for var in "${REQUIRED_VARS[@]}"; do
  if [ -z "${!var:-}" ]; then
    printf >&2 "Error: Required environment variable %s is not set\n" "$var"
    exit 1
  fi
done

DOCKER_DB_CONTAINER=$DB_CONTAINER_NAME
DOCKER_DB_NAME=$DB_NAME
DOCKER_DB_USER=$DB_USERNAME

TIMESTAMP=$(date +"%Y-%m-%d-%H-%M-%S")

LOG_DIR="$APP_ROOT_DIR/logs"
LOG_PATH="$LOG_DIR/backup.log"
BACKUP_DIR="$APP_ROOT_DIR/backups"
BACKUP_PATH="$BACKUP_DIR/db-backup-$TIMESTAMP.dump"

mkdir -p "$BACKUP_DIR" "$LOG_DIR"

printf "Backing up database '%s' from container '%s'...\n" "$DOCKER_DB_NAME" "$DOCKER_DB_CONTAINER"

docker exec -i "$DOCKER_DB_CONTAINER" sh -c "pg_dump -F c -U \"$DOCKER_DB_USER\" \"$DOCKER_DB_NAME\" > /db.dump"
docker cp "$DOCKER_DB_CONTAINER:/db.dump" "$BACKUP_PATH"
docker exec -i "$DOCKER_DB_CONTAINER" rm -f /db.dump

printf "Backup successful: %s -> %s\n" "$TIMESTAMP" "$BACKUP_PATH"
printf "Backup successful: %s -> %s\n" "$TIMESTAMP" "$BACKUP_PATH" >> "$LOG_PATH"
