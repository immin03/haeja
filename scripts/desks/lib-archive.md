<!-- 2026-11-29 대표 지시("전부 다 해, 타이밍 괜찮을 때 바로 정리되게 예약해 놔")로 만든 1회성 작업 안내. 배경은 프로젝트 문서 claude/ops/scheduled-task-disk-incident-2026-11-29.md 와 claude/ops/storage-migration-plan-2026-11-22.md (3단계). -->

# 클립 창고(scripts/blog/media/lib) 줄이기 — 1회성 작업 안내

## WHY
- 2026-11-29: every scheduled task died at start ("Environment runner failed before Claude Code started (disk)") because the files on main had grown to 16.7 GB. They started again at 13.65 GB. After pruning published Emperor videos main is about 11.8 GB. The weekly desk warns at 12 GB.
- The biggest folder left is scripts/blog/media/lib (about 4.8 GB, 5,700 files: mp4 3.2 GB / 1,300 files, png·jpg·jpeg 1.3 GB, mp3 0.2 GB). Every long-form adds interview / news clips there, so it keeps growing.
- GOAL: get main to 9 GB or less without breaking a single render. If in doubt, keep the file. A smaller saving that is certainly safe beats a bigger one.

## HARD RULES
- Never rewrite history, never force-push, never delete branches, tags or releases (release tags yt-L… hold the long-form videos that the server uploads to YouTube; they also pin the old history, which is why the history cut was dropped on 2026-11-29).
- Never touch scheduled tasks. Never touch anything under scripts/side, social/side, docs/emperor (황제의 일기 / The Emperor's Diary belongs to another project), never touch 무지개편지.
- Do not change any long-form spec, script or published video. Do not start a full (non-draft) render of a published long-form: it would replace the published file.
- A long-form in production must not be disturbed: every file referenced by a spec whose youtube_posts row is not status 'uploaded', or whose scheduled_at is in the future or within the last 14 days, is KEPT. So is every file added or changed in the last 14 days (git log --since).
- No notifications (PushNotification / SendUserMessage / SendUserFile). Results go to the admin page (alert below) and the project doc.
- Commit messages in Korean, plain. Push with: commit → git pull --rebase origin main → git push origin HEAD:main (never force).

## SETUP
- Supabase project msjbrwyzkiueqnzjeicm (owner = publisher_id()). Repo: git clone --depth 1 --filter=blob:none --sparse https://github.com/immin03/haeja /tmp/haeja ; git sparse-checkout set --no-cone /scripts/ci /scripts/youtube /scripts/reels /scripts/desks /.github/workflows /supabase/functions/media-put /supabase/functions/media-offload ; use git add --sparse / git rm --sparse. File list with sizes without downloading: gh api "repos/immin03/haeja/git/trees/main:scripts/blog/media/lib" (or curl the same api.github.com URL); retry on failure.
- Existing tools: scripts/ci/media_store.py (put / get; get tries Storage then the site), workflow media-store (manual: uploads given repo paths to Storage bucket 'media', same path), Supabase function media-put (signs uploads; its allowed-path regex does NOT include scripts/blog/media/lib yet — add it, deploy, and write the same change to supabase/functions/media-put/index.ts if that file exists, otherwise create it from the deployed source), function media-offload + workflow media-offload (nightly prune of published videos; fixed 2026-11-29 — read it as the model: copy, check the stored size equals the repo size, only then git rm).
- Public copy address: https://msjbrwyzkiueqnzjeicm.supabase.co/storage/v1/object/public/media/<repo path> (HEAD gives content-length).

## STAGE 0 — MEASURE (always)
1. Current size of main (sum of blob sizes) and of the lib folder by extension.
2. Reference map: for every file in lib, find where its basename is mentioned — scripts/youtube/long/specs/*.json, scripts/reels/specs/*.json, any other spec / json / py / md under scripts/ and social/youtube/*/meta.json. (Sparse-checkout those small text files; do not download media.) Classify each lib file:
   - U = mentioned nowhere.
   - P = mentioned only by specs whose content is published more than 14 days ago (youtube_posts status 'uploaded' and scheduled_at < now() - 14 days; reels: social_posts posted and older than 14 days).
   - K = everything else (in production, recent, mentioned by code, or changed in the last 14 days) → KEEP, never touched.
3. Write the counts and GB per class to the record (end of this file's REPORT section).

## STAGE 1 — COPY TO STORAGE (safe; nothing is deleted)
Copy every U and P file to Storage at the same path (media-store workflow in batches of about 60 paths, or the function), then verify each by HEAD: stored size must equal the repo size. Files that fail stay class K.

## STAGE 2 — REMOVE CLASS U (only files copied and verified in stage 1)
Before removing, look once more for dynamic use: scripts that pick lib files by pattern or folder listing (glob, os.listdir, prefixes such as il_, commons_, globe_, mem_, pov_) — any file that such a pattern can match is K, not U. Then git rm --sparse the rest in one commit and add them to a manifest scripts/blog/media/lib_stored.json ({"<file name>": <size>}, sorted) so they can be found later. Message: what was removed, how many GB, "Storage 사본 확인, 되돌리기: 이 커밋 revert".

## STAGE 3 — CLASS P (only if stage 0–2 went cleanly AND main is still above 9 GB)
P files are needed again only if an old long-form or reel is re-rendered (yt-long re-renders long-forms marked '숫자 오래됨'; reels workflows re-render on spec change). So first add a fetch step, test it, and only then remove:
1. Write scripts/ci/lib_fetch.py: given spec files, collect every lib file name they mention, and for each one that is missing locally but listed in lib_stored.json, download it with media_store.get into scripts/blog/media/lib/. It must fail the job loudly if a listed file cannot be downloaded.
2. Call it in the render workflows right before the render step, for exactly the specs that run will render (read scripts/youtube/long/build.py and the reels build to see how targets are chosen; do not download the whole manifest on every run — Storage egress costs money).
3. TEST before removing anything in class P: prove on one old published long-form that the fetch step restores every file its spec needs — run lib_fetch.py locally in a scratch checkout where those files are absent and compare names and sizes with the repo. Then let one normal scheduled render of the day pass with the new step in place (it must still succeed). Do NOT trigger a render of a published long-form to test.
4. Only if both checks pass: remove class P files (copied + verified) in one commit and add them to the manifest. If anything is unclear, stop after step 2 or 3 and report — leaving P in the repo is fine.

## STOP CONDITIONS
Stop and report (do not improvise) if: a Storage copy cannot be verified; the function deploy fails; a workflow you edited fails once; main already ≤ 9 GB after stage 2; you are not sure whether a file is used.

## REPORT (always, even on failure)
- insert into docs (owner, collection, id, data) values (publisher_id(), 'alerts', 'lib-archive-<KST date>', jsonb_build_object('at', now(), 'level', 'info', 'title', '클립 창고 정리 결과', 'body', '<저장소 A→B GB · 옮긴 파일 N개 · 남긴 이유 한 줄 · 다음에 할 일 한 줄>', 'read', false, 'push', false, 'source', '클립 창고 정리')) on conflict (owner, collection, id) do update set data = excluded.data, updated_at = now();
- Append a dated section "## 결과 <KST date>" to this file (what was measured, done, skipped and why; how to revert) and push.
- FINAL MESSAGE one line: "완료: 저장소 A→B GB · U n개 · P n개 정리" / "중단: <단계> · <이유>".
