vllm serve /mnt/d/modelscope/Qwen3-4B-Instruct-2507 \
--served-model-name Qwen3-4B-Instruct-2507 \
--gpu-memory-utilization 0.85 \
--max-model-len 20480 \
--max-num-seqs 20 \
--port 8000 \
--quantization bitsandbytes \
--enable-lora \
--lora-modules Qwen3-4B-Instruct-2507-outline-sft=/mnt/d/modelscope/Qwen3-4B-Instruct-2507-outline-sft/checkpoint-39 \
--max-lora-rank 32