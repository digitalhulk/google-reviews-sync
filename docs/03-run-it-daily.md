# 3. Run it every day

Pick **one** option.

## Option A: GitHub Actions (computer can stay off) - recommended
1. Make your own **private** copy of this repo (Use this template, or fork it and make it private).
2. Copy `examples/github-actions-daily-sync.yml` to `.github/workflows/daily-sync.yml`.
3. Add 4 repository secrets: `GBP_TOKEN_JSON` (whole content of your `token.json`), `GBP_SITE_URL`,
   `GBP_SITE_KEY`, `GBP_LOCATION`.
4. Actions tab > *Daily Google reviews sync* > **Run workflow** to test it.

GitHub's scheduler can start a run late, sometimes by hours. For reviews that is fine.

## Option B: Windows Task Scheduler
1. Open **Task Scheduler > Create Task**.
2. Trigger: Daily, e.g. 10:00. Settings: tick **Run task as soon as possible after a scheduled start is missed**.
3. Action: start a program
   - Program: `C:\Windows\System32\conhost.exe`
   - Arguments: `--headless C:\path\to\google-reviews-sync\examples\run_sync.cmd`

**Why conhost?** On Windows 11, Windows Terminal hosts console tasks by default and the task gets killed
at once with code `0xC000013A` (log shows only `^C`). Starting it through `conhost.exe --headless`
avoids that, and no window pops up.

Check it: right-click the task > **Run**, then look at `examples\sync.log`.

## Option C: macOS / Linux cron
```bash
crontab -e
# every day at 10:00
0 10 * * * cd /path/to/folder-with-your-.env && gbp-reviews-sync run >> sync.log 2>&1
```

Next: [4. Troubleshooting](04-troubleshooting.md)
