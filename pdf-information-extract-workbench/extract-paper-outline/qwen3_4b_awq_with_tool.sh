vllm serve /mnt/d/modelscope/Qwen3-4B-AWQ  \
--served-model-name Qwen3-4B-AWQ \
--gpu-memory-utilization 0.85 \
--max-model-len 20480 \
--max-num-seqs 2 \
--port 8000 \
--enable-auto-tool-choice \
--reasoning-parser qwen3 \
--tool-call-parser qwen3_coder