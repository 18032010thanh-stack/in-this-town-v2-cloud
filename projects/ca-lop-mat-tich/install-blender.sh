#!/usr/bin/env bash
set -euo pipefail
file="$RUNNER_TEMP/town-blender.tar.xz"
checksum=8019580ee1b7262e505f4196a00237ccf743c88d205b38d34201510676e60b09
check() { printf '%s  %s\n' "$checksum" "$file" | sha256sum --check --status; }
if [[ -f $file ]] && check; then exit 0; fi
for host in https://mirror.blender.org https://ftp.halifax.rwth-aachen.de/blender https://mirrors.ocf.berkeley.edu/blender https://download.blender.org; do
    if curl --fail --silent --show-error --location --retry 1 --connect-timeout 20 --max-time 480 \
        "$host/release/Blender5.0/blender-5.0.1-linux-x64.tar.xz" --output "$file" && check; then
        exit 0
    fi
done
echo 'Không tải được bộ cài Blender 5.0.1 đúng checksum' >&2
exit 1
