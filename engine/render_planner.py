"""Plan parallel chapter/scene chunk rendering for 8-15 min 1080p long-form videos on GitHub Actions
and prove the finish time against the 60-minute pre-publish deadline."""
import math
from dataclasses import dataclass

FPS = 24
MAX_PARALLEL_JOBS = 20          # GitHub Free concurrent job limit (public repos); keep headroom below
JOB_TIMEOUT_MIN = 30            # per-chunk budget; hard Actions cap is 360 min
# Measured/assumed on a 4-vCPU ubuntu-latest runner: seconds of render per second of output video
RENDER_RATIO = {"simple": 1.2, "standard": 2.0, "heavy": 3.5}
SETUP_MIN = 3.0                 # checkout + npm ci (cached) + browser + ffmpeg
UPLOAD_MIN = 1.0
STITCH_MIN_PER_10MIN_VIDEO = 4.0   # concat copy + loudnorm two-pass + mux
QC_MIN = 4.0                    # frame sampling + vision QC
QUEUE_BUFFER_MIN = 10.0         # runner queue delay allowance
PRE_PUBLISH_DEADLINE_MIN = 60

@dataclass
class Scene:
    id: str
    start_s: float
    end_s: float
    weight: str = "standard"
    chapter: int = 0
    @property
    def dur(self): return self.end_s - self.start_s

def plan_chunks(scenes, target_chunk_s=75.0):
    """Greedy packing on scene boundaries; chunks never split a scene; chunk edges align to whole frames."""
    if not scenes: raise ValueError("no scenes")
    chunks, cur = [], []
    for s in sorted(scenes, key=lambda s: s.start_s):
        if cur and (sum(x.dur for x in cur) + s.dur > target_chunk_s * 1.25 or s.chapter != cur[-1].chapter and sum(x.dur for x in cur) >= target_chunk_s*0.6):
            chunks.append(cur); cur = []
        cur.append(s)
    if cur: chunks.append(cur)
    plan = []
    for i, c in enumerate(chunks):
        start = c[0].start_s; end = c[-1].end_s
        f0 = round(start*FPS); f1 = round(end*FPS)
        secs = sum(s.dur*RENDER_RATIO[s.weight] for s in c)
        plan.append({"chunk": i, "scenes": [s.id for s in c], "frame_start": f0, "frame_end": f1,
                     "out_s": (f1-f0)/FPS, "est_render_min": secs/60.0})
    return plan

def timeline(plan, video_min):
    waves = math.ceil(len(plan)/MAX_PARALLEL_JOBS)
    # sort descending for longest-processing-time-first across slots
    est = sorted((c["est_render_min"] for c in plan), reverse=True)
    slots = [0.0]*min(MAX_PARALLEL_JOBS, len(plan))
    for e in est:
        i = slots.index(min(slots)); slots[i] += e + SETUP_MIN + UPLOAD_MIN
    render_wall = max(slots)
    stitch = STITCH_MIN_PER_10MIN_VIDEO * max(1.0, video_min/10.0)
    total = QUEUE_BUFFER_MIN + render_wall + stitch + QC_MIN
    return {"chunks": len(plan), "waves": waves, "render_wall_min": round(render_wall,1),
            "stitch_min": round(stitch,1), "qc_min": QC_MIN, "queue_buffer_min": QUEUE_BUFFER_MIN,
            "total_min": round(total,1), "slack_vs_deadline_min": round(PRE_PUBLISH_DEADLINE_MIN-total,1)}

def check(plan, video_min, lead_time_min=240):
    """Jobs are launched lead_time_min before publish (default 4h), so the 60 min deadline has big slack;
    this verifies the pipeline itself fits inside (lead_time - 60) and per-job timeouts hold."""
    t = timeline(plan, video_min)
    for c in plan:
        if c["est_render_min"] + SETUP_MIN + UPLOAD_MIN > JOB_TIMEOUT_MIN:
            raise ValueError(f"chunk {c['chunk']} exceeds job timeout")
    t["fits_before_deadline"] = t["total_min"] <= lead_time_min - PRE_PUBLISH_DEADLINE_MIN
    return t
