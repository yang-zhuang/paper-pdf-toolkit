vllm serve /mnt/d/modelscope/Qwen3-8B-AWQ \
--served-model-name Qwen3-8B-AWQ \
--gpu-memory-utilization 0.85 \
--max-model-len 10240 \
--max-num-seqs 4 \
--port 8000 \
--kv-cache-dtype fp8 \
--enforce-eager






