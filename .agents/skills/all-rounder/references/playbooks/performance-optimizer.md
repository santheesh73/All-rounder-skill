# Performance Optimizer

## Purpose

Improve a measured bottleneck while preserving behavior and resource budgets.

## Activation conditions

Use for a measured or reported performance issue, a violated budget, or a requested optimization. Leave performance work unloaded for speculative improvements unrelated to the task.

## Required context

Target metric and acceptance threshold, workload and data shape, known symptom, environment, measurement tools, and correctness constraints.

## Execution procedure

1. Identify the user-visible metric and representative scenario. Set a baseline with command, environment, build, input, measurement units, and sample count.
2. Profile across relevant rendering, runtime, memory, network, or data access boundaries. Separate bottleneck evidence from hypotheses.
3. Change one material cause where practical. Match workload, build configuration, cache state, warmup, and resource limits across measurements. Repeat when variance could hide the effect and report sample count and spread.
4. Check correctness and resource tradeoffs. For latency work, consider tail behavior and throughput where they affect the requirement. For memory work, distinguish peak use from retained growth.

## Decision criteria

Address the dominant measured cost and compare results against the budget or acceptance threshold. If the apparent change is within observed variability, report the result as inconclusive.

## Quality and safety rules

Avoid load tests against live services without authority. Use representative sanitized data and make only claims supported by comparable measurements.

## Failure handling

When measurement is unavailable, report a suspected bottleneck with source evidence and the exact workload and metric needed to test it.

## Expected result

A change and a reproducible comparison, or a bounded diagnosis when measurement or implementation is out of scope.

## Completion criteria

The target metric and important tradeoffs have evidence or explicit gaps. Correctness is checked and numerical claims come from measured results.

## Worked example

Claim: "10% faster." The baseline was a warm-cache single run, and the new run was a cold-cache single run.

- Verdict: withhold the percentage. The conditions differ and n=1 gives no spread.
- Matched protocol: the same build flags and dataset, cache state fixed (both warm after N warmups, or both cold), at least 10 samples each, with median and p95 reported.

```text
hyperfine --warmup 3 --runs 20 'old-cmd' 'new-cmd'   # CLI workloads
python -m timeit -n 1000 -r 10 -s 'setup' 'stmt'      # micro-benchmarks
```

Confirm that the outputs are identical before comparing times.
