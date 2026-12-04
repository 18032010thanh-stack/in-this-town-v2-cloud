#!/usr/bin/env bash
set -euo pipefail

project_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
runtime="$RUNNER_TEMP/town-story-engine"
clip="$runtime/bounce/clips/production"
checkpoint="$RUNNER_TEMP/town-voice"
source_commit=709befbdfc002d8065014fffa1e86fe174f5b930
blender_version=5.0.1
archive="$RUNNER_TEMP/town-blender.tar.xz"
checksum=8019580ee1b7262e505f4196a00237ccf743c88d205b38d34201510676e60b09

export PATH="$RUNNER_TEMP/town-python/bin:$PATH"
export LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
export PYTHONUNBUFFERED=1

setup() {
    curl --fail --silent --show-error --location --retry 3 \
        "https://codeload.github.com/CocajolaOffical/town-story-engine/tar.gz/$source_commit" \
        --output "$RUNNER_TEMP/town-source.tar.gz"
    mkdir -p "$runtime"
    tar -xzf "$RUNNER_TEMP/town-source.tar.gz" --strip-components=1 -C "$runtime"
    python3 -m venv "$RUNNER_TEMP/town-python"
    python -m pip -q install --disable-pip-version-check -r "$runtime/requirements.txt"
    install_packages ffmpeg libsndfile1 fonts-noto-core
    cd "$runtime"
    install_episode
}

install_episode() {
    local episode="$project_dir/episode"
    local setlib="$project_dir/setlib"
    if [[ -d $setlib ]]; then
        cp "$setlib/"{*.py,*.json} "$runtime/bounce/render/setlib/"
    fi
    if [[ -f $episode/install.py ]]; then
        python3 "$episode/install.py" "$runtime"
    fi
}

install_packages() {
    sudo apt-get update -qq
    sudo apt-get install -y -qq "$@" > "$RUNNER_TEMP/town-apt.log" 2>&1 || {
        tail -n 55 "$RUNNER_TEMP/town-apt.log" >&2
        return 1
    }
}

verify_blender() {
    printf '%s  %s\n' "$checksum" "$archive" | sha256sum --check --status
}

fetch_blender() {
    [[ ${GITHUB_ACTIONS:-} == true ]]
    if [[ -f $archive ]] && verify_blender; then return; fi
    local mirror
    for mirror in https://mirror.blender.org https://ftp.halifax.rwth-aachen.de/blender \
                  https://mirrors.ocf.berkeley.edu/blender https://download.blender.org; do
        if curl --fail --silent --show-error --location --retry 1 --connect-timeout 20 --max-time 480 \
            "$mirror/release/Blender5.0/blender-$blender_version-linux-x64.tar.xz" --output "$archive" &&
            verify_blender; then
            echo "Verified Blender $blender_version from $mirror"
            return
        fi
    done
    echo 'No mirror returned the verified Blender archive' >&2
    return 1
}

case "$1" in
    prepare)
        setup
        python make_video.py new production
        episode="$project_dir/episode"
        validation=()
        if [[ -d $episode ]]; then
            validation=(production)
            target=89
            cp "$episode"/{script.txt,plan.json} "$clip/"
            if [[ -f $episode/voice.wav ]]; then cp "$episode/voice.wav" "$clip/audio/vo_raw.wav"; fi
        else
            target=15
            cp examples/demo/{script.txt,plan.json} "$clip/"
        fi
        python "$project_dir/qa.py" validate "$clip" "${validation[@]}"
        if [[ -f $episode/install.py ]]; then
            python "$episode/install.py" --timings "$clip"
        elif [[ -f $episode/timings.json ]]; then
            audio="$episode/voice.wav"
            for source in "$episode/audio/"{vo.wav,vo_raw.wav,vo_raw.mp3}; do
                if [[ ! -f $audio && -f $source ]]; then audio="$source"; fi
            done
            ffmpeg -v error -xerror -nostdin -y -i "$audio" -map 0:a:0 -ac 1 -ar 48000 "$clip/audio/vo.wav"
            cp "$episode/timings.json" "$clip/timings.json"
        elif [[ -s $checkpoint/vo.wav && -s $checkpoint/timings.json ]]; then
            cp "$checkpoint/vo.wav" "$clip/audio/"
            cp "$checkpoint/timings.json" "$clip/"
        else
            if ! python make_video.py voice production --target "$target"; then
                [[ ! -f $episode/voice.wav ]] || exit 1
                python -m pip -q install --disable-pip-version-check kokoro-onnx
                python make_video.py voice production --target "$target" --redo
            fi
            mkdir -p "$checkpoint"
            cp "$clip/audio/vo.wav" "$clip/timings.json" "$checkpoint/"
        fi
        python "$project_dir/qa.py" validate-prepared "$clip"
        python make_video.py check production > "$clip/staging-check.txt"
        if ! grep -qx '0 problem(s)' "$clip/staging-check.txt"; then
            awk '/^[[:space:]]+- |problem\(s\)|PICTURE|WARNING|ERROR/ {print; found=1} END {if (!found) exit 1}' \
                "$clip/staging-check.txt" || tail -n 60 "$clip/staging-check.txt"
            exit 1
        fi
        python "$project_dir/qa.py" bake "$clip"
        if [[ "${CHECK_ONLY:-false}" != true && -f $episode/assets.py ]]; then
            python "$episode/assets.py" "$runtime" "$clip/harbor-assets"
        fi
        ;;
    blender)
        fetch_blender
        ;;
    segment)
        stage=$2 beat=$3 first=$4 last=$5
        fetch_blender
        install_packages ffmpeg libegl1 libegl-mesa0 libgl1-mesa-dri libxkbcommon0 xvfb xauth fonts-noto-core
        blender_dir="$RUNNER_TEMP/town-blender"
        mkdir -p "$blender_dir" "$runtime" "$RUNNER_TEMP/town-frames" "$RUNNER_TEMP/town-part"
        tar -xJf "$archive" --strip-components=1 -C "$blender_dir"
        curl --fail --silent --show-error --location --retry 3 \
            "https://codeload.github.com/CocajolaOffical/town-story-engine/tar.gz/$source_commit" |
            tar -xz --strip-components=1 -C "$runtime"
        install_episode
        if [[ -d $clip/harbor-assets/clothes ]]; then
            for texture in "$clip/harbor-assets/clothes/"*.png; do
                name=$(basename -- "$texture" .png)
                cp "$texture" "$runtime/assets/avatars_classic/$name/body.png"
            done
        fi
        frames="$RUNNER_TEMP/town-frames"
        log="$RUNNER_TEMP/town-blender.log"
        export TOWN_PREVIEW_STRIDE="${STRIDE:-1}"
        dof=0
        if [[ $TOWN_PREVIEW_STRIDE != 1 ]]; then dof=-1; fi
        status=0
        time xvfb-run -a "$blender_dir/blender" -b --python-exit-code 1 \
            --python "$runtime/bounce/render/blender_render.py" -- \
            "$clip/bakes/$beat.json" "$frames" --res "${WIDTH}x${HEIGHT}" --samples "$SAMPLES" \
            --blur 0 --dof "$dof" --quality "$stage" --frames "$first-$last" > "$log" 2>&1 || status=$?
        if [[ $status != 0 ]]; then
            if [[ $status == 139 ]] && grep -Fxq "RENDERED $first $last -> $frames" "$log"; then
                echo "Blender finished rendering before its shutdown crash. Validating the frames."
            else
                tail -n 60 "$log" >&2
                exit "$status"
            fi
        fi
        python3 "$project_dir/qa.py" frames "$frames" "$first" "$last" "$TOWN_PREVIEW_STRIDE"
        ffmpeg -v error -framerate "$FPS" -start_number "$first" -i "$frames/%04d.png" \
            -c:v libx264rgb -pix_fmt rgb24 -crf 0 -preset veryfast "$RUNNER_TEMP/town-part/frames.mkv"
        ;;
    assemble)
        setup
        python "$project_dir/qa.py" restore "$clip" "$RUNNER_TEMP/town-parts"
        python make_video.py post production
 python "$project_dir/keep_tail.py" "$clip"
        python "$project_dir/qa.py" video "$clip" "$2" "$RUNNER_TEMP/town-deliverables"
        ;;
    *) exit 2 ;;
esac
