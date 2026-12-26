# Rules for every agent working here (Romeo, Codex, Claude, Instinct)

**This repository is public.** It holds only the Karne site. Anything pushed to any branch, or put in a
pull request, issue or comment, can be read by everyone and stays in GitHub's history after it is closed.

Before every commit and push:

1. Run `git remote -v`. If the task is not about the Karne site, stop: the work belongs in its own private repository.
2. Run `git status` and add files by name. Never `git add -A` or `git add .` in a shared workspace: it picks up
   chat attachments (`media/`), drafts and leftovers of other tasks.
3. Run `python3 tools/guard.py`. It fails when a file lies outside the site's own folders.

Never here: other products, client names, prices, payments, server configuration, addresses, keys,
screenshots of private work, files people sent in chat. One task, one repository, one clean clone.

If something wrong was pushed, tell Gleb at once. Closing the pull request does not hide it.
