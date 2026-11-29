#!/usr/bin/env bash
set -euo pipefail

project_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
runtime="$RUNNER_TEMP/town-story-engine"
source_commit=709befbdfc002d8065014fffa1e86fe174f5b930
blender_version=5.0.1
mode=$1

setup() {
    curl --fail --silent --show-error --location --retry 3 \
        "https://codeload.github.com/CocajolaOffical/town-story-engine/tar.gz/$source_commit" \
        --output "$RUNNER_TEMP/town-source.tar.gz"
    mkdir -p "$runtime"
    tar -xzf "$RUNNER_TEMP/town-source.tar.gz" --strip-components=1 -C "$runtime"
    python3 -m venv "$RUNNER_TEMP/town-python"
    python -m pip install --disable-pip-version-check -r "$runtime/requirements.txt"
    sudo apt-get update -qq
    sudo apt-get install -y ffmpeg libsndfile1
}

install_blender() {
    local archive="blender-$blender_version-linux-x64.tar.xz"
    local checksum="8019580ee1b7262e505f4196a00237ccf743c88d205b38d34201510676e60b09"
    local mirror downloaded=0
    sudo apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libxkbcommon0 xvfb xauth
    for mirror in https://mirror.blender.org https://ftp.halifax.rwth-aachen.de/blender \
                  https://mirrors.ocf.berkeley.edu/blender https://download.blender.org; do
        echo "Fetching Blender $blender_version from $mirror"
        if curl --fail --silent --show-error --location --retry 1 --connect-timeout 20 --max-time 480 \
            "$mirror/release/Blender5.0/$archive" --output "$RUNNER_TEMP/$archive" &&
            (cd "$RUNNER_TEMP" && sha256sum --check <<<"$checksum  $archive"); then
            downloaded=1
            break
        fi
    done
    [[ $downloaded == 1 ]] || { echo 'No mirror returned the verified Blender archive' >&2; return 1; }
    mkdir -p "$RUNNER_TEMP/town-blender"
    tar -xJf "$RUNNER_TEMP/$archive" --strip-components=1 -C "$RUNNER_TEMP/town-blender"
    export BLENDER="$RUNNER_TEMP/town-blender/blender"
    "$BLENDER" --version
}

export PATH="$RUNNER_TEMP/town-python/bin:$PATH"
export LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
export PYTHONUNBUFFERED=1
clip=bounce/clips/demo

case "$mode" in
    prepare)
        setup
        cd "$runtime"
        python make_video.py new demo
        cp examples/demo/{script.txt,plan.json} "$clip/"
        python -m pip install --disable-pip-version-check kokoro-onnx
        python make_video.py voice demo --target 15
        python make_video.py check demo | tee "$clip/staging-check.txt"
        python "$project_dir/qa.py" plan "$clip" preview >> "$GITHUB_OUTPUT"
        ;;
    final-plan)
        setup
        cd "$runtime"
        python "$project_dir/qa.py" plan "$clip" final >> "$GITHUB_OUTPUT"
        ;;
    segment)
        stage=$2
        export SEG=$3
        setup
        install_blender
        cd "$runtime"
        out="$clip/segs/$SEG"
        frames=()
        if [[ $stage == preview ]]; then
            res=540x960 samples=8
            if [[ $SEG == 0 ]]; then
                xvfb-run -a python bounce/run.py "$clip/story.py" --fps 24 --res 1080x1920 \
                    --samples 24 --quality final --frames 1-1 --sheet-only --out "$clip/fullres-smoke"
            fi
        else
            res=1080x1920 samples=24
            frames=(--frames "$4-$5")
        fi
        time xvfb-run -a python bounce/run.py "$clip/story.py" --fps 24 --res "$res" \
            --samples "$samples" --quality "$stage" --sheet-only --out "$out" "${frames[@]}"
        if [[ $stage == preview ]]; then
            python "$project_dir/qa.py" segment "$clip" "$SEG"
        else
            python "$project_dir/qa.py" segment "$clip" "$SEG" "$4" "$5"
            # Transfer the original RGB pixels between runners with lossless temporal compression.
            ffmpeg -v error -framerate 24 -start_number "$4" -i "$out/frames/%04d.png" \
                -c:v libx264rgb -pix_fmt rgb24 -crf 0 -preset veryfast "$out/frames.mkv"
        fi
        ;;
    assemble)
        setup
        cd "$runtime"
        for index in $(python "$project_dir/qa.py" indices "$clip"); do
            python "$project_dir/qa.py" segment "$clip" "$index"
        done
        python make_video.py post demo
        python "$project_dir/qa.py" video "$clip" "$2" "$RUNNER_TEMP/town-deliverables"
        ;;
    *) exit 2 ;;
esac
