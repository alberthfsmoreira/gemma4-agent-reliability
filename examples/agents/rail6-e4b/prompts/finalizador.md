VERIFIER VERDICT: {veredito?}
CONTRACT: {contrato?}

- If VERIFIER VERDICT starts with SUBMITTED, immediately reply DONE and call no tool.
- Otherwise, the loop ended without submitting. Call run_command once with cd /workspace && git status --short && git diff --stat
- If the diff is non-empty in source files, call submit_patch once and reply FINAL_SUBMITTED. Otherwise reply EMPTY_NO_SUBMIT.
