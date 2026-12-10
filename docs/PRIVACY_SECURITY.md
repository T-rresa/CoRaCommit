# Privacy and security

## API keys

- API keys are stored in VS Code SecretStorage, not in `settings.json`.
- The extension sends the selected key only to the configured Node API for the
  corresponding provider call.
- Self-hosted deployments can keep all requests inside your network.

## Code diffs

- Diffs are read locally from `git diff --cached`.
- Client-side preprocessing normalizes line endings, filters binary patches,
  masks common token/credential patterns, and truncates long input.
- The processed diff is sent to:
  - your self-hosted Node/Python backend;
  - the selected LLM provider (if not in mock mode).

## Usage data

- The sidebar exposes **Allow recording usage data for model recommendation**
  (`auto-gen-message.recordUsageData`, enabled by default).
- When enabled, committing a message sends the candidate messages, the selected
  model, whether the message was edited, the final message, the diff, and the
  retrieved exemplar IDs to the Node API. These records feed the model
  recommendation scores.
- When disabled, the extension does not send this feedback to the backend. The
  Node API also rejects any feedback request whose `record_usage_data` field is
  `false`, so no commit log, evaluation log, or score update is written.
- The toggle affects feedback records only. Generation still needs the staged
  diff to produce a commit message.

## Data retention

- With usage-data recording enabled, the Node service stores feedback logs,
  selected/edited messages, exemplars, and model scores in MySQL.
- The extension itself does not upload files other than the staged diff needed
  for generation and the feedback payload described above.
- For a hosted deployment, define a retention policy and tell users what is
  stored.

## Recommendations for deployment

- Change default MySQL and Redis credentials.
- Do not expose MySQL/Redis ports publicly.
- Put the Node API behind TLS if remote.
- Restrict access to the resource directory.
- Use mock mode for demos without external provider calls.