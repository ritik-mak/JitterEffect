#!/usr/bin/env python3

from __future__ import annotations

import logging
import random
import tempfile
from pathlib import Path
import uuid

import cv2
import numpy as np
import moviepy.editor as mpy

from .audio_utils import _extract_audio, _detect_onsets
from .data_models import TrackedPoint
from .utility_functions import _sample_size_bell
from .video_operations import preserve_audio


def render_tracked_effect(
    video_in: Path,
    video_out: Path,
    *,
    fps: float | None,
    pts_per_beat: int,
    ambient_rate: float,
    jitter_px: float,
    life_frames: int,
    min_size: int,
    max_size: int,
    neighbor_links: int,
    orb_fast_threshold: int,
    bell_width: float,
    seed: int | None,
):
    """Generate a video where feature points are spawned on beats and tracked with LK optical flow.
    
    [TODO: Extract the make_frame() inner function to rendering_engine.py for better organization]
    [TODO: Extract point tracking logic (LK optical flow) to tracking_logic.py]
    [TODO: Extract point spawning logic to point_spawning.py]
    """

    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)

    if not video_in.exists():
        cwd = Path.cwd()
        nearby = [p.name for p in cwd.iterdir() if p.is_file()][:20]
        raise FileNotFoundError(
            f"Input video not found: {video_in}\n"
            f"Current working directory: {cwd}\n"
            f"Files here (up to 20): {nearby}\n"
            "Please pass a valid path with -i/--input or place the file at the expected location."
        )

    clip = mpy.VideoFileClip(str(video_in))
    if fps is None:
        fps = clip.fps

    # Pre-compute beat times
    wav_path = _extract_audio(video_in)
    onset_times = _detect_onsets(wav_path)
    logging.info("%d onsets detected", len(onset_times))

    # ORB detector for spawning
    orb = cv2.ORB_create(nfeatures=1500, fastThreshold=orb_fast_threshold)

    active: list[TrackedPoint] = []
    onset_idx = 0
    prev_gray: np.ndarray | None = None

    def make_frame(t: float):
        nonlocal prev_gray, onset_idx, active
        frame = clip.get_frame(t).copy()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        f_idx = int(round(t * fps))

        # 1. Track existing points with LK optical flow
        if prev_gray is not None and active:
            prev_pts = np.array([p.pos for p in active], dtype=np.float32).reshape(-1, 1, 2)
            next_pts, status, _ = cv2.calcOpticalFlowPyrLK(
                prev_gray, gray, prev_pts, None, winSize=(21, 21), maxLevel=3
            )
            new_active: list[TrackedPoint] = []
            for tp, new_pt, ok in zip(active, next_pts.reshape(-1, 2), status.reshape(-1)):
                if not ok:
                    continue
                x, y = new_pt
                if 0 <= x < w and 0 <= y < h and tp.life > 0:
                    tp.pos = new_pt
                    tp.life -= 1
                    if jitter_px > 0:
                        tp.pos += np.random.normal(0, jitter_px, size=2)
                        tp.pos[0] = np.clip(tp.pos[0], 0, w - 1)
                        tp.pos[1] = np.clip(tp.pos[1], 0, h - 1)
                    new_active.append(tp)
            active = new_active

        # 2. Spawn new points on each beat that has passed
        while onset_idx < len(onset_times) and t >= onset_times[onset_idx]:
            logging.debug("Beat @ %.2fs — spawning points", onset_times[onset_idx])
            kps = orb.detect(gray, None)
            # Sort by response strength
            kps = sorted(kps, key=lambda k: k.response, reverse=True)
            target_spawn = random.randint(1, pts_per_beat)
            spawned = 0
            for kp in kps:
                if spawned >= target_spawn:
                    break
                x, y = kp.pt
                if any(np.linalg.norm(tp.pos - (x, y)) < 10 for tp in active):
                    continue  # too close to an existing point
                size = _sample_size_bell(min_size, max_size, bell_width)
                # generate random label
                r = random.random()
                if r < 0.33:
                    label = ''.join(random.choices('ABCDEF0123456789', k=6))
                elif r < 0.66:
                    label = str(random.randint(1, 999))
                else:
                    label = str(uuid.uuid4())[:8]

                # text styling attributes
                font_scale = random.uniform(1.0, 1.8)  # larger text than before
                text_color = random.choice([(255, 255, 255), (0, 0, 0), (255, 0, 255)])  # white/black/purple (BGR)
                vertical = random.random() < 0.25  # 25% chance to render vertically

                active.append(TrackedPoint((x, y), life_frames, size, label, font_scale, text_color, vertical))
                spawned += 1
            logging.info("Spawned %d points", spawned)
            onset_idx += 1

        # 2b. Ambient random spawns each frame (noise)
        if ambient_rate > 0:
            noise_n = np.random.poisson(ambient_rate / fps)
            for _ in range(noise_n):
                x = random.uniform(0, w)
                y = random.uniform(0, h)
                size = _sample_size_bell(min_size, max_size, bell_width)
                label_choices = [
                    ''.join(random.choices('ABCDEF0123456789', k=6)),
                    str(random.randint(1, 999)),
                    str(uuid.uuid4())[:8],
                ]
                label = random.choice(label_choices)

                # text styling attributes (ambient)
                font_scale = random.uniform(1.0, 1.8)
                text_color = random.choice([(255, 255, 255), (0, 0, 0), (255, 0, 255)])
                vertical = random.random() < 0.25

                active.append(TrackedPoint((x, y), life_frames, size, label, font_scale, text_color, vertical))

        # 3. Draw edges (nearest neighbors)
        coords = [tp.pos for tp in active]
        for i, p in enumerate(coords):
            dists = [ (j, np.linalg.norm(p - coords[j])) for j in range(len(coords)) if j != i ]
            dists.sort(key=lambda x: x[1])
            for j, _ in dists[:neighbor_links]:
                cv2.line(frame, tuple(p.astype(int)), tuple(coords[j].astype(int)), (255, 255, 255), 1)

        # 4. Draw squares for each point
        for tp in active:
            x, y = tp.pos
            s = tp.size
            tl = (int(x - s // 2), int(y - s // 2))
            br = (int(x + s // 2), int(y + s // 2))
            # Invert colors inside box for pop effect
            roi = frame[tl[1]:br[1], tl[0]:br[0]]
            if roi.size:
                frame[tl[1]:br[1], tl[0]:br[0]] = 255 - roi
            cv2.rectangle(frame, tl, br, (255, 255, 255), 1)
            # draw label text with new styling
            if tp.vertical:
                y_cursor = tl[1] + 2
                line_height = int(12 * tp.font_scale)
                for ch in tp.label:
                    cv2.putText(
                        frame,
                        ch,
                        (tl[0] + 2, y_cursor),
                        cv2.FONT_HERSHEY_PLAIN,
                        tp.font_scale,
                        tp.text_color,
                        1,
                        cv2.LINE_AA,
                    )
                    y_cursor += line_height
                    if y_cursor > br[1] - 2:
                        break  # stop if text would overflow box
            else:
                cv2.putText(
                    frame,
                    tp.label,
                    (tl[0] + 2, br[1] - 4),
                    cv2.FONT_HERSHEY_PLAIN,
                    tp.font_scale,
                    tp.text_color,
                    1,
                    cv2.LINE_AA,
                )

        prev_gray = gray
        return frame

    # First render the video without audio (faster)
    out_clip = mpy.VideoClip(make_frame, duration=clip.duration)
    temp_video = video_out.with_stem(f"{video_out.stem}_temp")
    out_clip.write_videofile(str(temp_video), fps=fps, codec="libx264", audio=False)
    
    # Then attach the original audio in a separate step
    preserve_audio(video_in, temp_video, video_out)
    
    # Clean up temporary file
    temp_video.unlink()