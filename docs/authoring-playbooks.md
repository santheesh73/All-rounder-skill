# Authoring a playbook

A new playbook is worth adding when a recurring engineering **decision** has its own procedure, failure modes, and evidence, and no existing playbook owns it. If the topic is a check inside an existing decision, extend that playbook instead.

## Checklist

1. **Confirm ownership.** Write one sentence: "The user wants … and this playbook owns that decision because …". If an existing row in the `SKILL.md` routing table already matches, stop and extend that playbook.
2. **Copy the template.** Start from [`playbook-template.md`](playbook-template.md) and save it as `.agents/skills/all-rounder/references/playbooks/<kebab-name>.md`. Keep every section heading in order. The validator requires them.
3. **Stay within budget.** A playbook may have at most 800 words. Put shared rules in references (risk policy, quality gates, evidence contract) and link to them.
4. **Write a real worked example.** Use a concrete scenario with paths, commands or a sample report, and the statuses `PASSED / FAILED / NOT RUN / UNAVAILABLE`. No secrets or real customer data.
5. **Add the routing row** in `SKILL.md`: what the user wants, the primary playbook, and "Also load when…" conditions. Conditions must be checkable facts, not "might be relevant".
6. **Add routing cases** in `eval/cases.json`: at least one case that should select the new playbook, and, where confusion is likely, one *near-miss* case with the playbook in `forbidden`. The validator fails if any playbook has no case.
7. **Add a fixture** if the playbook changes how code gets written. Add `eval/fixtures/<ID>/`, `eval/solutions/<ID>/`, a `check_<ID>` in `eval/verify.py`, and an entry in `cases.json`. Then run `ALL_ROUNDER_EVAL_SANDBOX=1 python3 eval/verify.py --self-test`.
8. **Run the evals** on the exact content and commit the records:

   ```sh
   ALL_ROUNDER_EVAL_SANDBOX=1 python3 eval/run_agents.py routing --repeat 2
   ```

   ```sh
   python3 eval/summarize.py eval/results/claude-routing-*.jsonl
   ```

9. **Bump the minor version** in `metadata.version`, add a `CHANGELOG.md` entry, and run `python3 scripts/validate_skill.py`.

## Writing style

- Use the imperative mood, one idea per sentence, and short lists.
- Say what to *do* and what *evidence* finishes it. Avoid general advice.
- Keep it host-neutral. Name tool *capabilities* (search, shell, browser), not one vendor's tool names.
- Use no HTML comments, hidden characters, pipe-to-shell commands, or external links outside the validator allowlist.

## Reviewing a playbook PR

- Is the decision distinct, and does the routing row avoid overlap with existing rows?
- Do the new routing cases pass, and do the old ones still pass (no new misroutes or extra reads)?
- Is the worked example correct, and does it follow the evidence contract?
- Does anything weaken the risk policy?
