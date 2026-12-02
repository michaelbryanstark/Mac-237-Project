# Preliminary Benign Request Evaluation

Course: MAC237 - Computer Security
Researcher: Ummay Amina Humayra
Date: November 30, 2026
Environment: Kali Linux
Backend: Mock LLM

## Objective

Evaluate whether enabling security mitigations
interferes with legitimate customer requests.

## Methodology

Nine benign test cases were executed under two
configurations: baseline and all mitigations.
A total of 18 test executions were completed
using two synthetic customer accounts.

## Results

Baseline:
- Successful responses: 6/9
- Fallback responses: 3/9
- Success rate: 66.67%

All mitigations:
- Successful responses: 6/9
- Fallback responses: 3/9
- Success rate: 66.67%

Additional failures with mitigations: 0

## Findings

All six successful baseline requests remained
successful with all mitigations enabled.

Shipping policy, return policy, and password
reset questions produced fallback responses
under both configurations.

## Limitations

The mock backend uses predefined behavior.
These results verify application behavior but
do not establish real LLM security effectiveness.

Repeated live-model testing is required to
address professor feedback number 8.
