# Attach images to a PR

`gh` and the GitHub API can't upload images. Check each image for secrets and private information before publishing it, and keep the files small. Then use the first of these that works:

1. **Browser upload (preferred).** With a browser tool signed in to GitHub, open the PR, attach the images to a comment and submit it. GitHub hosts them as lasting `user-attachments` URLs. Posting the comment is publishing, so the delivery caller's authority applies.
2. **Assets branch.** Commit the images to a throwaway branch such as `pr-assets/<pr-number>` (never the PR's own branch, the target or the default branch), push it, and link the `raw.githubusercontent.com` URLs. In a private repository they don't show for other viewers. Say in the PR that the branch can be deleted after the merge.
3. **Preview link.** Link the deployment preview, name the routes and viewports to check, and say that the images aren't attached.
