## Git

Git is an open-source distributed version control system that keeps track of every change made to a file.

## GitHub

GitHub is a developer platform that helps developers host, manage and collaborate with other developers and users.

## Uses of Git and GitHub

- It keeps a full history of changes, so I can go back to an older version if something breaks.
- Many people can work on the same project at the same time without overwriting each other's work.
- Changes are reviewed through pull requests before they go into `main`.

## Key concepts

- **Repository:** the project folder that Git tracks along with its full history.
- **Commit:** a saved snapshot of the changes with a short message describing what was done.
- **Branch:** a separate line of work so changes can be made without touching the `main` branch.
- **Pull request (PR):** a request to add the changes from one branch into another so others can review them first.
- **Merge:** joining the changes from one branch into another.
- **Remote:** the online copy of a repository hosted on GitHub usually named `origin`.
- **Merge conflict:** when two people change the same line and Git cannot decide which one to keep, so it has to be fixed by hand.
- **.gitignore:** a file that lists what Git should not track like passwords or `.env` files.

## Main commands

- `git init`: starts a new Git repo in the current folder.
- `git clone`: copies an existing repo from GitHub to my machine along with its full history.
- `git status`: shows what has changed, what is staged, and which branch I'm on.
- `git add file`: moves my changes to the staging area which decides what goes into the next commit.
- `git commit -m "message"`: saves the staged changes as a snapshot in the history.
- `git log`: shows the list of past commits.
- `git diff`: shows exactly what lines I changed, before I stage or commit them.

## How to use git in main project

- Each task gets its own commit with a clear message.
- Work on specific branch and never directly on `main`.
- Secrets like the database URL stay in `.env` and are listed in `.gitignore` so they are never pushed to internet.