import json
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg

from draft_etsy_reader import DRAFT_FOLDER, find_draft_inputs


REPORT_FILE_NAME = "video_flow_report.json"
READY_VIDEO_FOLDER_NAME = "ready_photos"
READY_VIDEO_FILE_NAME = "ready_video.mp4"

# Etsy listing video slot: square 1080x1080, mp4/h264, up to 100MB, ~3-15s.
ETSY_VIDEO_WIDTH = 1080
ETSY_VIDEO_HEIGHT = 1080
ETSY_VIDEO_MAX_BYTES = 100 * 1024 * 1024
ETSY_VIDEO_MIN_SECONDS = 3
ETSY_VIDEO_MAX_SECONDS = 15


def ffmpeg_path():
    return imageio_ffmpeg.get_ffmpeg_exe()


def read_video_duration(video_path):
    result = subprocess.run(
        [ffmpeg_path(), "-i", str(video_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", result.stderr)

    if not match:
        return None

    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def resize_draft_video(input_path, output_path, width=ETSY_VIDEO_WIDTH, height=ETSY_VIDEO_HEIGHT):
    """Fit the source video into Etsy's required frame size.

    Only the frame size changes: the video is scaled down to fit inside
    width x height and padded with black bars if needed. Nothing is cropped,
    trimmed, or re-edited.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    video_filter = (
        f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black"
    )

    command = [
        ffmpeg_path(), "-y",
        "-i", str(input_path),
        "-vf", video_filter,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "128k",
        str(output_path),
    ]

    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    if result.returncode != 0 or not output_path.exists():
        raise RuntimeError(f"ffmpeg failed to resize video {input_path}: {result.stderr[-2000:]}")

    return output_path


def process_draft_video(input_path, output_path):
    input_path = Path(input_path)
    output_path = Path(output_path)

    if output_path.exists() and output_path.stat().st_mtime >= input_path.stat().st_mtime:
        return "reused_existing_ready_video"

    resize_draft_video(input_path, output_path)
    return "resized_to_etsy_video_size"


def process_draft_product_video(product_report):
    """Create a copy of the Desktop/DRAFT ETSY video resized to Etsy's listing video size."""
    product_folder = Path(product_report["product_folder"])
    ready_folder = Path(product_report.get("ready_photos_folder") or product_folder / READY_VIDEO_FOLDER_NAME)
    report_path = product_folder / REPORT_FILE_NAME
    video_path = product_report.get("video")

    ready_folder.mkdir(parents=True, exist_ok=True)

    if not video_path:
        report = {
            "product_id": product_report["product_id"],
            "has_video": False,
            "ready_video": None,
            "warnings": ["No video file found in Desktop/DRAFT ETSY"],
        }
        with open(report_path, "w", encoding="utf-8") as file:
            json.dump(report, file, indent=2, ensure_ascii=False)
        return report_path, report

    warnings = []
    input_path = Path(video_path)
    output_path = ready_folder / READY_VIDEO_FILE_NAME

    status = process_draft_video(input_path, output_path)
    duration = read_video_duration(output_path)
    size_bytes = output_path.stat().st_size

    if duration is not None and not (ETSY_VIDEO_MIN_SECONDS <= duration <= ETSY_VIDEO_MAX_SECONDS):
        warnings.append(
            f"Video duration is {duration:.1f}s; Etsy expects "
            f"{ETSY_VIDEO_MIN_SECONDS}-{ETSY_VIDEO_MAX_SECONDS}s "
            "(content was not trimmed; Etsy may reject it or trim it on upload)"
        )

    if size_bytes > ETSY_VIDEO_MAX_BYTES:
        warnings.append(f"Video file is {size_bytes / (1024 * 1024):.1f}MB; Etsy's limit is 100MB")

    report = {
        "product_id": product_report["product_id"],
        "has_video": True,
        "source_video": str(input_path),
        "ready_video": str(output_path),
        "ready_video_folder": str(ready_folder),
        "status": status,
        "duration_seconds": duration,
        "size_bytes": size_bytes,
        "target_size": f"{ETSY_VIDEO_WIDTH}x{ETSY_VIDEO_HEIGHT}",
        "warnings": warnings,
    }

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    return report_path, report


def main():
    product_report = find_draft_inputs()
    report_path, report = process_draft_product_video(product_report)

    print(f"Draft folder: {DRAFT_FOLDER}")
    print(f"Report saved: {report_path}")
    print(f"Has video: {report['has_video']}")

    if report["has_video"]:
        print(f"Ready video: {report['ready_video']}")
        print(f"Duration: {report['duration_seconds']}")
        print(f"Size: {report['size_bytes']} bytes")

    print("Warnings:")
    for warning in report["warnings"]:
        print(f"- {warning}")

    if not report["warnings"]:
        print("- none")


if __name__ == "__main__":
    main()
