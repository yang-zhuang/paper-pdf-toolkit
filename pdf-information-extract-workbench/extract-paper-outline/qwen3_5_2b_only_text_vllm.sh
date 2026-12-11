vllm serve /mnt/d/modelscope/Qwen3.5-2B \
--served-model-name Qwen3.5-2B \
--gpu-memory-utilization 0.85 \
--max-model-len 20480 \
--max-num-seqs 20 \
--port 8000 \
--quantization bitsandbytes \
--language-model-only