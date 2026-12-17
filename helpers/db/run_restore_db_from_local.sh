#!/bin/bash

# Script to restore PostgreSQL database from local dump file into Docker container.
#
# Usage:
#   run_restore_db_from_local.sh [-d APP_ROOT_DIR] [-e ENV_FILE] [-f BACKUP_FILENAME]
#
# Arguments:
#   -d APP_ROOT_DIR: The root directory of the application. Defaults to repository root.
#   -e ENV_FILE: The environment file to load (e.g. dev.env, prod.env). Defaults to 'dev.env'.
#   -f BACKUP_FILENAME: Specific backup file to restore. Defaults to the most recent dump in backups/.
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
BACKUP_FILENAME=""

while getopts "d:e:f:" opt; do
  case $opt in
    d)
      APP_ROOT_DIR=$OPTARG
      ;;
    e)
      ENV_FILE=$OPTARG
      ;;
    f)
      BACKUP_FILENAME=$OPTARG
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
LOG_PATH="$LOG_DIR/restore.log"
BACKUP_DIR="$APP_ROOT_DIR/backups"

if [[ -z "$BACKUP_FILENAME" ]]; then
  if [ ! -d "$BACKUP_DIR" ] || [ -z "$(ls -A "$BACKUP_DIR" 2>/dev/null)" ]; then
    printf >&2 "Error: No backups found in %s\n" "$BACKUP_DIR"
    exit 1
  fi
  BACKUP_FILENAME=$(ls -t "$BACKUP_DIR" | head -n 1)
fi

RESTORE_PATH="$BACKUP_DIR/$BACKUP_FILENAME"

if [[ ! -f "$RESTORE_PATH" ]]; then
  printf >&2 "Error: Backup file not found: %s\n" "$RESTORE_PATH"
  exit 1
fi

printf "Restoring database '%s' from '%s' into container '%s'...\n" "$DOCKER_DB_NAME" "$RESTORE_PATH" "$DOCKER_DB_CONTAINER"

docker cp "$RESTORE_PATH" "$DOCKER_DB_CONTAINER:/db.dump"
docker exec -i "$DOCKER_DB_CONTAINER" sh -c "pg_restore -d \"$DOCKER_DB_NAME\" -U \"$DOCKER_DB_USER\" /db.dump --clean --no-owner"
docker exec -i "$DOCKER_DB_CONTAINER" rm -f /db.dump

mkdir -p "$LOG_DIR"
printf "Restore successful: %s <- %s\n" "$TIMESTAMP" "$BACKUP_FILENAME"
printf "Restore successful: %s <- %s\n" "$TIMESTAMP" "$BACKUP_FILENAME" >> "$LOG_PATH"
