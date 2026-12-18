#!/usr/bin/env bash
# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements. See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership. The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License. You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied. See the License for the
# specific language governing permissions and limitations
# under the License.
set -euo pipefail

repo=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
revision=$(git -C "$repo" rev-parse "${OFBIZ_E2E_SOURCE_REF:-HEAD}^{commit}")
name=${OFBIZ_E2E_NAME:-ofbiz-e2e-local}
port=${OFBIZ_E2E_PORT:-8443}
image="ofbiz-e2e-source:${revision:0:12}"
label=org.apache.ofbiz.e2e.instance
url="https://localhost:$port/catalog/control/login"

fail() { printf '%s\n' "$*" >&2; exit 1; }
[[ $name =~ ^ofbiz-e2e-[a-z0-9-]+$ ]] || fail 'Instance name must start with ofbiz-e2e-.'
[[ $port =~ ^[0-9]+$ && $port -ge 1024 && $port -le 65535 ]] || fail 'Invalid port.'

owned() {
    [[ $(docker inspect --format "{{index .Config.Labels \"$label\"}}" "$name") == "$name" ]] \
        || fail "Refusing to manage an unrelated container: $name"
}

build() {
    if docker image inspect "$image" >/dev/null 2>&1; then
        [[ $(docker image inspect --format '{{index .Config.Labels "org.opencontainers.image.revision"}}' "$image") == "$revision" ]] \
            || fail 'Image revision label does not match the requested source.'
        return
    fi
    # Export committed source with Linux line endings even on a Windows checkout.
    # The directory is retained for diagnosis; no existing workspace is removed.
    context=$(mktemp -d "${TMPDIR:-/tmp}/ofbiz-e2e-build.XXXXXXXX")
    git -c core.autocrlf=false -c core.eol=lf -C "$repo" archive "$revision" | tar -x -C "$context"
    docker build --target demo --label "org.opencontainers.image.revision=$revision" \
        --tag "$image" "$context"
}

ready() {
    for ((attempt=0; attempt<180; attempt++)); do
        [[ $(docker inspect --format '{{.State.Running}}' "$name") == true ]] \
            || fail "Container stopped; inspect with: $0 logs"
        # OFBiz's development certificate is self-signed. This probes HTTP and
        # rendering output; it does not prove browser trust or a browser journey.
        # The authenticated controller intentionally returns 401 with its login
        # form. Do not mistake that expected status for a failed application.
        if response=$(curl --ipv4 --silent --noproxy '*' --insecure --location --max-time 10 \
                --write-out $'\n%{http_code}' "$url") \
            && [[ ${response##*$'\n'} =~ ^(200|401)$ ]] \
            && [[ $response == *'name="USERNAME"'* && $response == *'name="PASSWORD"'* ]] \
            && response=$(curl --ipv6 --silent --noproxy '*' --insecure --location --max-time 10 \
                --write-out $'\n%{http_code}' "$url") \
            && [[ ${response##*$'\n'} =~ ^(200|401)$ ]] \
            && [[ $response == *'name="USERNAME"'* && $response == *'name="PASSWORD"'* ]]; then
            printf 'Login form ready: %s\nSource: %s\n' "$url" "$revision"
            return
        fi
        sleep 2
    done
    fail "Login form did not become ready; inspect with: $0 logs"
}

up() {
    build
    if docker container inspect "$name" >/dev/null 2>&1; then
        owned
        [[ $(docker inspect --format '{{.Image}}' "$name") == $(docker image inspect --format '{{.Id}}' "$image") ]] \
            || fail 'Existing instance uses a different image. Choose a new instance name and port.'
        ipv4=false
        ipv6=false
        while IFS= read -r binding; do
            case $binding in
                "127.0.0.1:$port") ipv4=true ;;
                "[::1]:$port") ipv6=true ;;
                *) fail 'Existing instance has an unexpected port binding.' ;;
            esac
        done <<< "$(docker port "$name" 8443/tcp)"
        [[ $ipv4 == true && $ipv6 == true ]] \
            || fail 'Existing instance needs both loopback bindings; choose a new instance name and port.'
        if [[ $(docker inspect --format '{{.State.Running}}' "$name") != true ]]; then
            docker start "$name" >/dev/null
        fi
    else
        mounts=()
        for directory in runtime config lib-extra; do
            volume="$name-$directory"
            if docker volume inspect "$volume" >/dev/null 2>&1; then
                [[ $(docker volume inspect --format "{{index .Labels \"$label\"}}" "$volume") == "$name" ]] \
                    || fail "Refusing to reuse an unrelated volume: $volume"
            else
                docker volume create --label "$label=$name" "$volume" >/dev/null
            fi
            mounts+=(--mount "type=volume,source=$volume,target=/ofbiz/$directory")
        done
        MSYS_NO_PATHCONV=1 docker run --detach --name "$name" --label "$label=$name" \
            --publish "127.0.0.1:$port:8443" --publish "[::1]:$port:8443" "${mounts[@]}" "$image" >/dev/null
    fi
    ready
}

case ${1:-up} in
    build) build ;;
    up) up ;;
    status) owned; docker inspect --format '{{.State.Status}} {{.Image}}' "$name"; docker port "$name" ;;
    logs) owned; docker logs --tail 100 "$name" ;;
    restart) owned; docker restart "$name" >/dev/null; ready ;;
    reset)
        # Reset creates a fresh namespace. Previous data, credentials, volumes,
        # containers and logs remain available; nothing is deleted or re-seeded.
        [[ -n ${2:-} && $2 != "$name" ]] || fail 'Usage: OFBIZ_E2E_PORT=<unused-port> install-ofbiz.sh reset ofbiz-e2e-<new-name>'
        [[ $2 =~ ^ofbiz-e2e-[a-z0-9-]+$ ]] || fail 'Invalid new instance name.'
        docker container inspect "$2" >/dev/null 2>&1 && fail 'Reset requires a new instance name.'
        for directory in runtime config lib-extra; do
            docker volume inspect "$2-$directory" >/dev/null 2>&1 && fail 'Reset requires unused volume names.'
        done
        name=$2
        up
        ;;
    *) fail 'Usage: install-ofbiz.sh [build|up|status|logs|restart|reset <new-name>]' ;;
esac
