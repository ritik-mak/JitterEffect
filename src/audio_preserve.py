from __future__ import annotations

from pathlib import Path
import argparse
import logging
import moviepy.editor as mpy


def preserve_audio(input_video: Path, video_without_audio: Path, out_path: Path, audio_codec: str = "aac") -> None:
	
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


def _parse_args() -> argparse.Namespace:
	p = argparse.ArgumentParser(description="Attach audio from an input video to a processed video file.")
	p.add_argument("-i", "--input", type=Path, required=True, help="Source video containing audio")
	p.add_argument("-v", "--video", type=Path, required=True, help="Processed video (video-only or different audio)")
	p.add_argument("-o", "--output", type=Path, required=True, help="Destination file path to write combined output")
	p.add_argument("--audio-codec", type=str, default="aac", help="Audio codec to use when writing (default: aac)")
	return p.parse_args()


def main() -> None:
	args = _parse_args()
	logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")
	preserve_audio(args.input, args.video, args.output, audio_codec=args.audio_codec)


if __name__ == "__main__":
	main()

