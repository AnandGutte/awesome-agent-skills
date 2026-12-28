#!/usr/bin/env bash
set -euo pipefail
# CPU-only, no inference API. Verify both artifacts before opening them.
cd "$RUNNER_TEMP"
download() {
  curl -fsSL --retry 3 --max-time 420 "$1" -o "$2"
  echo "$3  $2" | sha256sum -c -
}
download https://github.com/ggml-org/llama.cpp/releases/download/b8500/llama-b8500-bin-ubuntu-x64.tar.gz llama.tar.gz f143ec751cc9cb5b2276305dd7264d02d95cb8f825e1b914a18d8cc08f1a0039
digest=2bada8a7450677000f678be90653b85d364de7db25eb5ea54136ada5f3933730
download "https://registry.ollama.ai/v2/library/qwen2.5/blobs/sha256:$digest" model.gguf "$digest"
mkdir engine
tar xzf llama.tar.gz -C engine --strip-components=1
env -i PATH="$PATH" HOME="$RUNNER_TEMP" LD_LIBRARY_PATH="$RUNNER_TEMP/engine" \
  engine/llama-server -m model.gguf --host 127.0.0.1 --port 8088 -c 12288 -np 1 -t 4 \
  > model.log 2>&1 &
for i in {1..90}; do
  if curl -fs http://127.0.0.1:8088/health >/dev/null; then exit 0; fi
  sleep 1
done
tail -20 model.log
exit 1
