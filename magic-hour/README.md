# Magic Hour API scene-by-scene video test

The workflow is deliberately separate from the old cartoon character renderer. It uses
[Magic Hour's official video API](https://docs.magichour.ai/api-reference/video-projects/text-to-video)
to depict **events**, rather than repeating one backdrop.

## Android instructions

1. Visit [Magic Hour - Storyboard and AI scenes](https://github.com/6-nithiss/ai-story-video-studio/actions/workflows/magic-hour-studio.yml), then **Run workflow**.
2. Paste your What If narration. Set **scenes = 1** and **mode = plan** first.
   This generates a distinct scene storyboard without API calls or spending credits.
3. Download the job artifact and review `storyboard.json`.
4. To check actual credit pricing, create an API key at
   [Magic Hour Developer Hub](https://magichour.ai/developer).
   Add it to GitHub under **Settings → Secrets and variables → Actions → New repository secret**,
   using the exact name `MAGIC_HOUR_API_KEY`. Never paste the API key into chat or a GitHub issue.
5. Run again with **mode = estimate**, which uses read-only requests to check the current
   API price and balance. This does NOT create video or spend credits.
6. Only if you approve the estimate, choose **mode = generate**, tick
   **confirm_spending**, and set **max_credits** to the largest amount you're willing to spend.
   If the API estimate exceeds your cap or balance, generation is blocked.
7. Download the completed job artifact, which contains the individual scene MP4(s)
   and a combined **silent** 16:9 MP4.

## Safeguards and limits

- **Defaults:** one 3-second 16:9 scene, `mode = plan`, and credit cap = 0. Nothing
  automatically charges credits. No GitHub push trigger and no scheduled task.
- Magic Hour API account pricing may differ from web prices; the **72-credit website
  quote must not be assumed to equal the API cost**.
- Estimate uses `GET /v1/estimate/video` and `GET /v1/account`.
  The actual generation uses `POST /v1/text-to-video`, only after approval.
- Provider requests are charged when queued. If a job is submitted but then fails
  or times out, **do not re-run** the workflow before recovering the original project
  ID via `projects.json` or the Magic Hour Library: otherwise duplicate charges are possible.
- The storyboard logic is heuristic, not AI comprehension. For unsupported topics it
  **refuses** to use generic unrelated backgrounds.
- This is the **first integration and quality-testing workflow**, not a complete
  paste-script-to-voiced-video studio. Narration, synchronized subtitles and
  cross-scene audio mastering are **not yet connected** to the new Magic Hour output;
  the assembled preview is silent.
- Disable Magic Hour Auto Reload in your account if you want to avoid the platform
  automatically buying additional credit packs.
- **Commercial licensing:** Free credits alone do not necessarily grant permission
  to monetize generated footage. Check your account's current terms before posting.

Docs: [API request format](https://docs.magichour.ai/api-reference/video-projects/text-to-video),
[credit estimation](https://docs.magichour.ai/api-reference/video-projects/estimate-video-credits),
[account balance](https://docs.magichour.ai/api-reference/account/get-account-details).
