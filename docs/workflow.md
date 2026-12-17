# Local two-model workflow

Open the repository root in OpenCode Desktop 2. Keep credentials in the local provider settings. Choose OpenAI with ChatGPT sign-in for planning and DeepSeek with an API key for implementation. Do not put keys in project files. Model calls send selected context to the corresponding provider.

Use a read-only planning agent with shell, edits and delegation disabled. Give the build agent the [diagnostic commands](diagnostics.md). Bind both the agent and model on each project slash command. Selecting an agent alone can leave the previous session model active. Verify the provider before starting a long device run.

For long-lived projects, keep a single index pointing to a replaceable snapshot, open risks and a short backlog. Load validation tables, decisions and work logs on demand. After a test phase, save only a short [handoff](controller-handoff.md), review the diff and start a fresh session. Never commit local device data or personal prompts.
