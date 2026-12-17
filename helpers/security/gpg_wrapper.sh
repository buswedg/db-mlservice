#!/bin/bash

# Script to encrypt or decrypt files using GPG and AES256 cipher.
#
# Usage:
#   gpg_wrapper.sh [-f INPUT_FILE] [-e ENC_MODE]
#
# Arguments:
#   -f INPUT_FILE: The file to encrypt or decrypt.
#   -e ENC_MODE: The encryption mode. Use 'encrypt' or 'decrypt'.
#
# Examples:
#   gpg_wrapper.sh -f dev.env -e encrypt
#   gpg_wrapper.sh -f dev.env.gpg -e decrypt

set -euo pipefail

INPUT_FILE=""
MODE=""

while getopts "f:e:" opt; do
  case $opt in
    f)
      INPUT_FILE=$OPTARG
      ;;
    e)
      MODE=$OPTARG
      ;;
    \?)
      printf >&2 "Invalid option: -%s\n" "$OPTARG"
      exit 1
      ;;
    :)
      printf >&2 "Option -%s requires an argument\n" "$OPTARG"
      exit 1
      ;;
  esac
done

if [[ -z "$INPUT_FILE" ]]; then
  printf >&2 "Error: Input file not specified. Use the -f option.\n"
  exit 1
fi

if [[ -z "$MODE" ]]; then
  printf >&2 "Error: Encryption mode not specified. Use the -e option.\n"
  exit 1
fi

function encrypt_file {
  local target="$1"
  local output="${target}.gpg"
  while true; do
    read -r -s -p "Enter passphrase (min 10 characters): " PASSPHRASE
    echo
    if [ ${#PASSPHRASE} -ge 10 ]; then
      break
    else
      echo "Error: Passphrase must be at least 10 characters long"
    fi
  done
  printf "Encrypting %s...\n" "$target"
  printf '%s' "$PASSPHRASE" | gpg --symmetric \
      --cipher-algo AES256 \
      --output "$output" \
      --pinentry-mode loopback \
      --passphrase-fd 0 \
      --batch --yes \
      "$target"
  printf "Done. Encrypted file: %s\n" "$output"
}

function decrypt_file {
  local target="$1"
  if [[ "$target" != *.gpg ]]; then
    printf >&2 "Error: %s is not a .gpg file\n" "$target"
    exit 1
  fi
  local output="${target%.gpg}"
  read -r -s -p "Enter passphrase: " PASSPHRASE
  echo
  printf "Decrypting %s...\n" "$target"
  printf '%s' "$PASSPHRASE" | gpg --decrypt \
      --cipher-algo AES256 \
      --output "$output" \
      --pinentry-mode loopback \
      --passphrase-fd 0 \
      --batch --yes \
      "$target"
  printf "Done. Decrypted file: %s\n" "$output"
}

if [[ "$MODE" == "encrypt" ]]; then
  encrypt_file "$INPUT_FILE"
elif [[ "$MODE" == "decrypt" ]]; then
  decrypt_file "$INPUT_FILE"
else
  printf >&2 "Error: Invalid mode '%s'. Use 'encrypt' or 'decrypt'.\n" "$MODE"
  exit 1
fi
