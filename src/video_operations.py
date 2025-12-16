from __future__ import annotations

from pathlib import Path
import logging
import moviepy.editor as mpy


def preserve_audio(input_video: Path, video_without_audio: Path, out_path: Path, audio_codec: str = "aac") -> None:
    """Copy the audio track from `input_video` and attach it to `video_without_audio`.

    Args:
        input_video: path to the source video that contains the desired audio.
        video_without_audio: path to a video file containing the processed video (may have no audio or different audio).
        out_path: destination path to write the combined file.
        audio_codec: audio codec to use when writing (default: aac).

    The function will re-encode the output video using MoviePy's write_videofile.
    """
    input_video = Path(input_video)
    video_without_audio = Path(video_without_audio)
    out_path = Path(out_path)

    if not input_video.exists():
        raise FileNotFoundError(f"Input (audio source) not found: {input_video}")
    if not video_without_audio.exists():
        raise FileNotFoundError(f"Video file not found: {video_without_audio}")

    # Load clips
    src = mpy.VideoFileClip(str(input_video))
    vid = mpy.VideoFileClip(str(video_without_audio))

    # Prefer the source audio if available
    if src.audio is None:
        logging.warning("Source video has no audio track; output will be written without audio.")
        combined = vid
    else:
        combined = vid.set_audio(src.audio)

    # Write final file. Keep fps same as processed video.
    combined.write_videofile(str(out_path), fps=vid.fps or None, codec="libx264", audio_codec=audio_codec)