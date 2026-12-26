#!/usr/bin/env bash
owner="JLBBARCO"
repo="programs-manager"


# When this script is fetched from the 'beta' branch it should use the
# latest prerelease artifact; when fetched from 'main' it should use the
# latest stable release. Set here according to file branch.
SCRIPT_BRANCH="${AIP_BRANCH:-${SCRIPT_BRANCH:-main}}"
SCRIPT_BRANCH="$(printf '%s' "$SCRIPT_BRANCH" | tr '[:upper:]' '[:lower:]' | xargs)"
REQUESTED_VERSION="${AIP_VERSION:-}"
REQUESTED_VERSION="$(printf '%s' "$REQUESTED_VERSION" | sed 's/^[vV]//' | xargs)"

OS_TYPE=$(uname -s)
APP_NAME="Programs Manager"
APP_SLUG="programs-manager"
INSTALL_ROOT="/opt"
APP_DIRECTORY="$INSTALL_ROOT/$APP_NAME"

run_privileged() {
    if [ "$EUID" -eq 0 ]; then
        "$@"
    else
        sudo "$@"
    fi
}

if [ "$OS_TYPE" == "Linux" ]; then
    ASSET_PATTERN="programs-manager-linux.tar.gz"
    BINARY_NAME="Programs Manager/Programs Manager"
    VERSION_FILE_NAME="Programs Manager/version.txt"
fi

resolve_local_build() {
    local source_path
    source_path="${BASH_SOURCE[0]}"

    if [ -z "$source_path" ] || [ ! -f "$source_path" ]; then
        return 1
    fi

    local script_dir
    script_dir="$(cd "$(dirname "$source_path")" && pwd)"

    for candidate_dir in dist build; do
        local search_root="${script_dir}/${candidate_dir}"
        if [ -d "$search_root" ]; then
            local found_exe
            found_exe="$(find "$search_root" -type f \( -name "Programs Manager" -o -name "Programs Manager.exe" \) 2>/dev/null | sort -r | head -n 1)"
            if [ -n "$found_exe" ]; then
                printf '%s\n' "$found_exe"
                return 0
            fi
        fi
    done

    return 1
}

# Prints "download_url<TAB>tag_name" for the release that should be used
# (latest prerelease on develop, latest stable release otherwise).
fetch_release_info() {
    local asset_pattern="$1"

    if [ -n "$REQUESTED_VERSION" ]; then
        if command -v python3 >/dev/null 2>&1; then
            python3 - "$owner" "$repo" "$asset_pattern" "$REQUESTED_VERSION" <<'PY'
import json
import sys
import urllib.request

owner, repo, asset_pattern, version = sys.argv[1:5]
api_url = f"https://api.github.com/repos/{owner}/{repo}/releases/tags/v{version}"

with urllib.request.urlopen(api_url) as response:
    release = json.load(response)

for asset in release.get("assets", []):
    if asset.get("name") == asset_pattern:
        print(f"{asset.get('browser_download_url', '')}\t{release.get('tag_name', '')}")
        raise SystemExit(0)

raise SystemExit(1)
PY
            return $?
        fi

        local version_json version_url version_tag
        version_json="$(curl -fsSL "https://api.github.com/repos/$owner/$repo/releases/tags/v$REQUESTED_VERSION")" || return 1
        version_url="$(printf '%s' "$version_json" | grep "browser_download_url" | grep "$asset_pattern" | head -n1 | cut -d '"' -f4)"
        version_tag="$(printf '%s' "$version_json" | grep '"tag_name"' | head -n1 | cut -d '"' -f4)"
        [ -n "$version_url" ] || return 1
        printf '%s\t%s\n' "$version_url" "$version_tag"
        return 0
    fi

    if [ "$SCRIPT_BRANCH" = "beta" ] || [ "$SCRIPT_BRANCH" = "develop" ]; then
        if command -v python3 >/dev/null 2>&1; then
            python3 - "$owner" "$repo" "$asset_pattern" <<'PY'
import json
import sys
import urllib.request

owner, repo, asset_pattern = sys.argv[1:4]
api_url = f"https://api.github.com/repos/{owner}/{repo}/releases"

with urllib.request.urlopen(api_url) as response:
    releases = json.load(response)

prereleases = [r for r in releases if r.get("prerelease")]
prereleases.sort(key=lambda r: r.get("published_at") or "", reverse=True)

for release in prereleases:
    for asset in release.get("assets", []):
        if asset.get("name") == asset_pattern:
            print(f"{asset.get('browser_download_url', '')}\t{release.get('tag_name', '')}")
            raise SystemExit(0)

raise SystemExit(1)
PY
            return $?
        fi
        return 1
    fi

    if command -v python3 >/dev/null 2>&1; then
        python3 - "$owner" "$repo" "$asset_pattern" <<'PY'
import json
import sys
import urllib.request

owner, repo, asset_pattern = sys.argv[1:4]
api_url = f"https://api.github.com/repos/{owner}/{repo}/releases/latest"

with urllib.request.urlopen(api_url) as response:
    release = json.load(response)

for asset in release.get("assets", []):
    if asset.get("name") == asset_pattern:
        print(f"{asset.get('browser_download_url', '')}\t{release.get('tag_name', '')}")
        raise SystemExit(0)

raise SystemExit(1)
PY
        return $?
    fi

    local json_data url tag
    json_data="$(curl -fsSL "https://api.github.com/repos/$owner/$repo/releases/latest")"
    url="$(printf '%s' "$json_data" | grep "browser_download_url" | grep "$asset_pattern" | head -n1 | cut -d '"' -f4)"
    tag="$(printf '%s' "$json_data" | grep '"tag_name"' | head -n1 | cut -d '"' -f4)"
    if [ -z "$url" ]; then
        return 1
    fi
    printf '%s\t%s\n' "$url" "$tag"
    return 0
}

get_local_version() {
    local version_file="$1"
    if [ ! -f "$version_file" ]; then
        return 1
    fi
    local value
    value="$(grep -m1 '^system_version=' "$version_file" | cut -d '=' -f2- | tr -d '\r' | xargs)"
    if [ -z "$value" ]; then
        return 1
    fi
    printf '%s\n' "$value"
}

# Strips the leading 'v' from a tag, e.g. v3.02.4 -> 3.02.4
normalize_version() {
    printf '%s' "$1" | sed 's/^[vV]//'
}

download_and_install() {
    local url="$1"
    echo "[programs-manager] Downloading native binary for $OS_TYPE..."
    if [ "$EUID" -ne 0 ] && ! command -v sudo >/dev/null 2>&1; then
        echo "[programs-manager] sudo is required to install the application under $INSTALL_ROOT." >&2
        exit 1
    fi
    if ! run_privileged mkdir -p "$APP_DIRECTORY"; then
        echo "[programs-manager] Cannot create $APP_DIRECTORY. Installation requires administrator privileges." >&2
        exit 1
    fi

    local archive="$APP_DIRECTORY/temp.tar.gz"
    local extract_root
    extract_root="$(run_privileged mktemp -d "$INSTALL_ROOT/.programs-manager.XXXXXX")" || {
        echo "[programs-manager] Cannot create a temporary install directory under $INSTALL_ROOT. Installation requires administrator privileges." >&2
        exit 1
    }
    if ! run_privileged curl -fL "$url" -o "$archive"; then
        run_privileged rm -f "$archive"
        run_privileged rmdir "$extract_root"
        echo "[programs-manager] Download failed." >&2
        exit 1
    fi
    if ! run_privileged tar -xzf "$archive" -C "$extract_root"; then
        run_privileged rm -f "$archive"
        run_privileged rm -rf "$extract_root"
        echo "[programs-manager] Could not extract the downloaded application." >&2
        exit 1
    fi
    if ! run_privileged test -d "$extract_root/$APP_NAME"; then
        run_privileged rm -f "$archive"
        run_privileged rm -rf "$extract_root"
        echo "[programs-manager] The downloaded archive does not contain the application directory." >&2
        exit 1
    fi
    run_privileged rm -f "$archive"
    if ! run_privileged rm -rf "$APP_DIRECTORY" || ! run_privileged mv "$extract_root/$APP_NAME" "$APP_DIRECTORY"; then
        run_privileged rm -rf "$extract_root"
        echo "[programs-manager] Could not replace the installed application in $APP_DIRECTORY." >&2
        exit 1
    fi
    run_privileged rmdir "$extract_root" || {
        echo "[programs-manager] Could not clean up the temporary install directory $extract_root." >&2
        exit 1
    }
}

LOCAL_BUILD_PATH="$(resolve_local_build 2>/dev/null || true)"
if [ -n "$LOCAL_BUILD_PATH" ]; then
    echo "[programs-manager] Local build found: $LOCAL_BUILD_PATH"
    exec "$LOCAL_BUILD_PATH"
fi

# Busca e baixa a versão solicitada ou a mais recente antes de executar.
if [ ! -x "$INSTALL_ROOT/$BINARY_NAME" ]; then
    if [ -n "$REQUESTED_VERSION" ]; then
        echo "[programs-manager] Program not found. Downloading version $REQUESTED_VERSION..."
    else
        echo "[programs-manager] Program not found. Downloading the latest version..."
    fi
    RELEASE_INFO="$(fetch_release_info "$ASSET_PATTERN" || true)"
    if [ -z "$RELEASE_INFO" ]; then
        echo "[programs-manager] Error: could not locate the asset for $ASSET_PATTERN"
        exit 1
    fi
    URL="$(printf '%s' "$RELEASE_INFO" | cut -f1)"
    download_and_install "$URL"
else
    echo "[programs-manager] Installed program found. Checking version..."
    LOCAL_VERSION="$(get_local_version "$INSTALL_ROOT/$VERSION_FILE_NAME" || true)"
    RELEASE_INFO="$(fetch_release_info "$ASSET_PATTERN" || true)"

    if [ -n "$RELEASE_INFO" ]; then
        URL="$(printf '%s' "$RELEASE_INFO" | cut -f1)"
        TAG="$(printf '%s' "$RELEASE_INFO" | cut -f2)"
        LATEST_VERSION="$(normalize_version "$TAG")"

        TARGET_VERSION="$LATEST_VERSION"
        if [ -z "$LOCAL_VERSION" ]; then
            echo "[programs-manager] version.txt not found in the installed copy. Installing version $TARGET_VERSION..."
            download_and_install "$URL"
        elif [ -n "$TARGET_VERSION" ] && [ "$LOCAL_VERSION" != "$TARGET_VERSION" ]; then
            if [ -n "$REQUESTED_VERSION" ]; then
                echo "[programs-manager] Requested version $TARGET_VERSION. Updating from $LOCAL_VERSION..."
            else
                echo "[programs-manager] New version available ($TARGET_VERSION). Updating from $LOCAL_VERSION..."
            fi
            download_and_install "$URL"
        else
            echo "[programs-manager] Requested version is already installed (version $LOCAL_VERSION)."
        fi
    else
        if [ -n "$REQUESTED_VERSION" ]; then
            echo "[programs-manager] Error: could not switch to requested version $REQUESTED_VERSION. The current installation was not started."
            exit 1
        fi
        echo "[programs-manager] Could not check for updates. Using the installed version."
    fi
fi

# Executa
exec "$INSTALL_ROOT/$BINARY_NAME"

# Fecha o terminal do shell (Se estiver rodando via terminal)
if [ -n "$PS1" ]; then
    echo "[programs-manager] Closing terminal..."
    sleep 1
    kill -9 $PPID
fi
