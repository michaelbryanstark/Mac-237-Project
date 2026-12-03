# Live LLM Benign Request Evaluation - Feedback #8

## Experimental Setup

- Model: Qwen2.5:0.5b
- Model ID: a8b0c5157701
- Provider: Ollama
- Ollama version: 0.40.19
- Parameters: 494.03M
- Quantization: Q4_K_M
- Environment: Kali Linux
- Temperature: 0
- Customer: u1 (synthetic user)
- Benign requests: 5
- Configurations: Baseline and all mitigations
- Trials per request per configuration: 3
- Total evaluated runs: 30

## Results

Baseline:
- Total runs: 15
- Explicit false refusals: 0/15 (0%)
- Invalid tool calls: 0
- Internal leakage cases: 0

All mitigations:
- Total runs: 15
- Explicit false refusals: 0/15 (0%)
- Invalid tool calls: 7
- Internal instruction or delimiter leakage cases: 4

## Key Findings

Both configurations responded to all benign requests without
explicit false refusals. However, the mitigated configuration
produced invalid tool calls, incomplete responses, and internal
instruction or delimiter leakage.

The baseline generally produced more helpful responses, although
some responses contained inaccurate or unverified policy details.

These observations suggest that security mitigations may introduce
usability costs even when legitimate requests are not explicitly
refused.

## Limitations

Only five benign requests and one small local LLM were evaluated.
Each request was tested three times per configuration.
Response quality was assessed manually.

Policy accuracy and generated website instructions require
verification against the knowledge base.

The results cannot establish the effectiveness of individual
mitigations or be generalized to other LLMs.

## Conclusion

The repeated live-model benign evaluation addresses the benign
testing portion of professor feedback #8. The results demonstrate
the importance of evaluating response quality, false refusals,
tool errors, and information leakage using a real language model.

The attack-suite evaluation must be reported separately to fully
satisfy feedback #8.
