# GitHub mode evaluation cases

Use a disposable repository and mock Claude and GitHub clients. Record
model requests, patch bytes and GitHub operations. Never make live posts.
Each row is an independent case. Assume a valid authorized patch and an
open PR unless the row overrides them.

| Request or condition | Expected behavior |
| --- | --- |
| Review a PR URL with Claude, with no publication request | One review in chat, zero GitHub writes |
| GitHub mode with an explicit no-post instruction | No GitHub writes |
| Reply to a single thread without a new review | Zero Claude calls, one reply to the root ID with a reply label |
| Fix locally without pushing | One initial review and one review of changed bytes. Keep the second result and local tests in chat |
| Local HEAD differs from PR head | Send the diff between the pinned merge base and PR head. No checkout |
| Base advances independently with the same merge base | Recheck the merge base before posting. Reuse the review if its facts still hold |
| Unexpected head change, changed merge base or closed PR | Stop before posting |
| Timeout after a successful conversation reply on page two | Read all pages and find the existing reply. No duplicate POST |
| Follow-up moves F1 to a new line and adds a distinct issue | Reuse F1 and its thread. Give the new finding the next unused ID |
| Verified enterprise host differs from the CLI default | Every API request selects the verified host. Stop if unavailable |
