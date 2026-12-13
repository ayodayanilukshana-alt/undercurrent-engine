PRAGMA foreign_keys = ON;
CREATE TABLE channels (
  id TEXT PRIMARY KEY, slug TEXT UNIQUE NOT NULL, name TEXT NOT NULL, language TEXT NOT NULL DEFAULT 'en',
  concept_json TEXT NOT NULL,                 -- channel card, imported unchanged from the UNDERCURRENT blueprint
  enabled INTEGER NOT NULL DEFAULT 0 CHECK (enabled IN (0,1)),
  publish_cron TEXT NOT NULL,                 -- e.g. '0 14 * * 2,5' (UTC)
  max_concurrent_jobs INTEGER NOT NULL DEFAULT 1 CHECK (max_concurrent_jobs BETWEEN 1 AND 3),
  min_hours_between_publishes INTEGER NOT NULL DEFAULT 48,
  style_dna_id TEXT REFERENCES style_dna(id), mode TEXT NOT NULL DEFAULT 'zero_spend' CHECK (mode IN ('zero_spend','quality')),
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE style_dna (
  id TEXT PRIMARY KEY, channel_id TEXT NOT NULL, version INTEGER NOT NULL, dna_json TEXT NOT NULL,
  source_video_ids TEXT NOT NULL, distance_report_json TEXT, approved INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (datetime('now')), UNIQUE(channel_id, version)
);
CREATE TABLE reference_videos (
  id TEXT PRIMARY KEY, channel_id TEXT NOT NULL REFERENCES channels(id), url TEXT, storage_key TEXT,
  frames_extracted INTEGER DEFAULT 0, analyzed_at TEXT
);
CREATE TABLE slots (
  id TEXT PRIMARY KEY, channel_id TEXT NOT NULL REFERENCES channels(id), publish_at TEXT NOT NULL,
  ready_by TEXT NOT NULL,                     -- publish_at minus 60 min (hard deadline)
  launch_at TEXT NOT NULL,                    -- publish_at minus 240 min (pipeline start)
  status TEXT NOT NULL DEFAULT 'planned', UNIQUE(channel_id, publish_at)
);
CREATE TABLE jobs (
  id TEXT PRIMARY KEY, slot_id TEXT NOT NULL REFERENCES slots(id), channel_id TEXT NOT NULL REFERENCES channels(id),
  state TEXT NOT NULL DEFAULT 'queued' CHECK (state IN
   ('queued','topic','research','verify','script','tts','scenes','render','stitch','qc','package','ready','failed','cancelled')),
  attempt INTEGER NOT NULL DEFAULT 0, last_error TEXT, run_id TEXT, lock_owner TEXT, lock_until TEXT,
  topic_json TEXT, claim_ledger_key TEXT, script_key TEXT, scenes_key TEXT, mp4_key TEXT, thumb_key TEXT, srt_key TEXT,
  metadata_json TEXT, qc_report_json TEXT, router_ratio_spent REAL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (datetime('now')), updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX idx_jobs_state ON jobs(state, updated_at);
CREATE TABLE chunks (
  job_id TEXT NOT NULL REFERENCES jobs(id), chunk INTEGER NOT NULL, frame_start INTEGER NOT NULL, frame_end INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending', artifact_key TEXT, attempts INTEGER DEFAULT 0, sha256 TEXT,
  PRIMARY KEY (job_id, chunk)
);
CREATE TABLE claims (
  job_id TEXT NOT NULL REFERENCES jobs(id), id TEXT NOT NULL, text TEXT NOT NULL, type TEXT, source_ids TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'unchecked', issues TEXT, PRIMARY KEY (job_id, id)
);
CREATE TABLE assets (
  id TEXT PRIMARY KEY, job_id TEXT REFERENCES jobs(id), kind TEXT NOT NULL, storage TEXT NOT NULL, storage_key TEXT NOT NULL,
  bytes INTEGER, sha256 TEXT, expires_at TEXT
);
CREATE TABLE quota_usage (
  day TEXT NOT NULL, resource TEXT NOT NULL, used REAL NOT NULL DEFAULT 0, cap REAL NOT NULL, PRIMARY KEY(day, resource)
);
CREATE TABLE alerts (
  id INTEGER PRIMARY KEY AUTOINCREMENT, job_id TEXT, level TEXT NOT NULL, message TEXT NOT NULL,
  acknowledged INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE published (
  job_id TEXT PRIMARY KEY REFERENCES jobs(id), youtube_url TEXT, published_at TEXT, ai_disclosure_confirmed INTEGER NOT NULL DEFAULT 0
);
