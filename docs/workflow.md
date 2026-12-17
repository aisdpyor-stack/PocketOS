# Local two-model workflow

Open the repository root in OpenCode Desktop 2. Keep credentials in the local provider settings. Choose OpenAI with ChatGPT sign-in for planning and DeepSeek with an API key for implementation. Do not put keys in project files. Model calls send selected context to the corresponding provider.

Keep planning read-only by default. To support exceptional tests, use a custom primary planning agent with shell, edits and delegation set to ask. The built-in Plan instructions may still reject edits even when permission rules allow requests. Give the build agent the [diagnostic commands](diagnostics.md). Bind both the agent and model on each project slash command. Selecting an agent alone can leave the previous session model active. Verify the provider before starting a long device run.

For long-lived projects, keep a single index pointing to a replaceable snapshot, open risks and a short backlog. Load validation tables, decisions and work logs on demand. After a test phase, save only a short [handoff](controller-handoff.md), review the diff and start a fresh session. Never commit local device data or personal prompts.

## Verify a switch

1. Start with the build model selected. Invoke the planning command and ask for a fact from the handoff.
2. Switch back with the build command, then select the planning agent manually and send an ordinary follow-up. Compare the completed messages in the local session export with the expected agent and model IDs. Keep the export private.
3. Test a harmless shell request and a disposable edit with auto-approval off. Decline both and check that no file appeared. Run the offline diagnostics tests in a fresh build session to check independent recovery.
