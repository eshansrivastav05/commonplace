# Commonplace

A daily Gemini fact for Vivaldi. Open **site/index.html** directly in a browser for a sample. The local file always shows the sample. The hosted version fetches the archive and checks again every 15 minutes while visible and when you return. Arrows become useful after two published entries.

## Publish

1. Review interests/*.txt before publishing. All files and their Git history will be public. Write one topic per line in any UTF-8 .txt file under interests/. Blank lines and lines starting with # are ignored. Keep topic names short. The chosen topic and up to 20 past facts on it go to Gemini.
2. Create an empty public repository named commonplace at https://github.com/new without a README, license or gitignore. Open PowerShell in the folder containing generate.py. With Git installed, replace USERNAME and run

       git init -b main
       git add .
       git commit -m "Create Commonplace"
       git remote add origin https://github.com/USERNAME/commonplace.git
       git push -u origin main

3. Under Settings → Pages → Build and deployment → Source select GitHub Actions. No additional workflow is needed.
4. Create a dedicated key at https://aistudio.google.com/api-keys and check project quota and billing. In GitHub Settings → Secrets and variables → Actions → New repository secret, name it GEMINI_API_KEY and paste the value. Never commit it. Review workflow and generator changes before merging contributions.
5. Open Actions → Daily fact → Run workflow. Choose main and run it. When both jobs are green, follow the deploy link. Check for today's date and Gemini · Folio 001.
6. On Vivaldi's Start Page choose Widgets → Webpage. Enter https://USERNAME.github.io/commonplace/ or use the widget menu → Change Webpage URL.

## Operation

The cron schedule is 05:17 UTC daily (00:17 EST or 01:17 EDT). Runs may be delayed. The script uses New York dates. To change regions adjust both the cron and ZoneInfo in generate.py. The archive lives in site/facts.json. Only site/ is deployed. The workflow needs permission to push to main. Pull with git pull --rebase before local edits because the bot commits daily.

Edit topics directly on GitHub and commit to main. Changes apply on the next generation. For an immediate replacement manually run Daily fact with Replace today's fact checked. Leave it unchecked to redeploy without spending a second request on an existing entry. Replacement preserves older days. Old versions remain in Git history.

The generator rotates topics, rejects exact repeats ignoring case and punctuation, and retries temporary errors or unusable answers up to three attempts total. Gemini can repeat an idea or make a mistake. Verify claims before citing them.

## Troubleshooting

- Missing workflow → check .github/workflows/daily.yml is at the repository root on main and Actions is enabled.
- API error → check the secret, model access and quota. Change the default gemini-3.1-flash-lite via Settings → Secrets and variables → Actions → Variables → New repository variable named GEMINI_MODEL. Use a bare model ID supporting generateContent.
- Push rejected → check branch rules and repository Actions policies. A concurrent edit may also require another run.
- Deploy error → check Pages source and github-pages environment rules. Rerun after fixing. A failed generation leaves the deployed page alone.
- Schedule stopped → check the Actions tab for a disabled schedule and re-enable it. GitHub may disable schedules after 60 days of inactivity.
