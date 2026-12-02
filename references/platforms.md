# Platform specs and safe zones

Presets in `library/presets/` already follow these. Figures checked 2026-12-02; platforms change limits often —
items marked *(unverified)* come from third-party guides, not official pages.

| Platform | Preset | Size | Length limit | Notes |
|---|---|---|---|---|
| YouTube (long-form) | `youtube` / `youtube-4k` | 1920×1080 / 3840×2160 | — | H.264 High, closed GOP, AAC 48 kHz, `+faststart`. 1080p30 ≈ 8 Mbps. [Official](https://support.google.com/youtube/answer/1722171) |
| YouTube Shorts | `reels` | 1080×1920 | ≤ 3 min | [Official](https://support.google.com/youtube/answer/15424877) |
| Instagram Reels | `reels` | 1080×1920 | 3 min *(press reports)* | Ads: keep the bottom 35% free of text (Meta developer docs) |
| Instagram/Facebook feed | `feed-4x5`, `square` | 1080×1350, 1080×1080 | — | 4:5 takes the most screen space in feeds |
| TikTok | `reels` | 1080×1920 (ads min 540×960) | Ads ≤ 10 min, ≤ 500 MB; organic limits vary *(unverified)* | [Ads specs](https://ads.tiktok.com/help/article/tiktok-auction-in-feed-ads) |
| LinkedIn | `linkedin`, `feed-4x5`, `square` | up to 4096×2304; 1:2.4–2.4:1 | 3 s – 15 min, ≤ 5 GB | [Official](https://www.linkedin.com/help/linkedin/answer/a548372) |
| X (Twitter) | `x` | 1280×720 / 1920×1080 | Free: 2 min 20 s, 512 MB; Premium: hours *(sources conflict)* | |
| WhatsApp / Telegram | `whatsapp` | 720×1280 | ~16 MB per video *(common limit)* | `vstudio compress in.mp4 15` |

## Safe zone for vertical video (9:16)
Worst case across Reels, TikTok and Shorts UI (a design heuristic, combining Meta's 14% top / 35% bottom / 6% sides
and the Shorts right-side buttons):

```
 y 0%   ┌──────────────┐
        │  (UI, avoid) │  top 14%
 y 14%  │ ┌──────────┐ │
        │ │  SAFE    │ │  x from 6% to 91%
        │ │  for text│ │
 y 65%  │ └──────────┘ │
        │ (UI/caption) │  bottom 35%: username, description, buttons
 y 100% └──────────────┘
```
Captions styles default to y = 0.64 (center of the caption block). Faces: eyes at about 30–40% of the height.

## Loudness
Social and YouTube: −14 LUFS integrated, true peak −1.5 dBTP (default). Broadcast: −23 (EBU R128). Podcast/web: −16.
