#!/usr/bin/env bash
# Installs the free creator stack into /opt/creator. Safe to re-run.
set -e
S=$PWD
export DEBIAN_FRONTEND=noninteractive
C=${CREATOR_HOME:-/opt/creator}; R=$C/repos; mkdir -p $R $C/logs
command -v uv >/dev/null || pip install -q uv
apt-get update -qq && apt-get install -y -qq zstd espeak-ng fonts-noto-core fonts-noto-color-emoji imagemagick sox >/dev/null

# Ollama + a small local model
command -v ollama >/dev/null || curl -fsSL https://ollama.com/install.sh | sh
ollama serve >$C/logs/ollama-setup.log 2>&1 & OP=$!; sleep 5
ollama pull llama3.2:3b >/dev/null; kill $OP || true

# Shared Python tools: voice, captions, cut-outs, silence cutting, downloads
[ -d $C/venv ] || uv venv -q -p 3.12 $C/venv
VIRTUAL_ENV=$C/venv uv pip install -q --index-strategy unsafe-best-match \
  --extra-index-url https://download.pytorch.org/whl/cpu torch torchaudio faster-whisper "av<16" edge-tts \
  kokoro kokoro-onnx soundfile scipy "rembg[cpu,cli]" auto-editor yt-dlp moviepy pillow openai google-genai "opencv-python-headless<5"
CERT=$($C/venv/bin/python -c "import certifi;print(certifi.where())")
if [ -f /root/.ccr/ca-bundle.crt ] && ! grep -q "$(sed -n 2p /root/.ccr/ca-bundle.crt)" "$CERT"; then cat /root/.ccr/ca-bundle.crt >> "$CERT"; fi
# Kokoro ONNX voice files (offline TTS for the case-study reel automation)
mkdir -p $C/models/kokoro; for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s $C/models/kokoro/$f ] || curl -fsSL -o $C/models/kokoro/$f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done
for b in edge-tts rembg auto-editor yt-dlp; do ln -sf $C/venv/bin/$b /usr/local/bin/$b; done

clone() { [ -d $R/$(basename $1) ] || git clone -q --depth 1 https://github.com/$1.git $R/$(basename $1); }
clone harry0703/MoneyPrinterTurbo
clone gyoridavid/short-video-maker
clone Anil-matcha/AI-Youtube-Shorts-Generator
clone Comfy-Org/ComfyUI
clone RayVentura/ShortGPT
[ -d $R/ComfyUI/custom_nodes/ComfyUI-Manager ] || git clone -q --depth 1 https://github.com/Comfy-Org/ComfyUI-Manager.git $R/ComfyUI/custom_nodes/ComfyUI-Manager

# MoneyPrinterTurbo (own venv) wired to local Ollama
cd $R/MoneyPrinterTurbo
[ -d .venv ] || uv venv -q -p 3.11 .venv
VIRTUAL_ENV=$PWD/.venv uv pip install -q -r requirements.txt
[ -f config.toml ] || cp config.example.toml config.toml
sed -i 's/^llm_provider = "moonshot"/llm_provider = "ollama"/' config.toml
sed -i 's|^ollama_base_url = ""|ollama_base_url = "http://127.0.0.1:11434/v1"|; s|^ollama_model_name = ""|ollama_model_name = "llama3.2:3b"|' config.toml

# ComfyUI (own venv, CPU torch) + Manager
cd $R/ComfyUI
[ -d .venv ] || uv venv -q -p 3.12 .venv
VIRTUAL_ENV=$PWD/.venv uv pip install -q --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu \
  torch torchvision torchaudio -r requirements.txt -r custom_nodes/ComfyUI-Manager/requirements.txt

# short-video-maker (Remotion + Kokoro + Whisper, REST and MCP server)
cd $R/short-video-maker
[ -d node_modules ] || npm install --silent --onnxruntime-node-install-cuda=skip
[ -f dist/index.js ] || { npx tsc --project tsconfig.build.json || true; npx vite build >/dev/null; }

# n8n (free Zapier)
command -v n8n >/dev/null || npm install -g --silent n8n

# Helper commands from the akshay007bot repo, when the session has it
for d in "$S/akshay007bot" "$S"; do [ -d "$d/creator-tools/bin" ] && ln -sf "$d"/creator-tools/bin/* /usr/local/bin/ && break; done
echo "creator stack ready in $C"
