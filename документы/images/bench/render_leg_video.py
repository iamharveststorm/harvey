"""Сборка MP4 из кадров Blender и русских подписей этапов."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / ".tmp" / "leg_assembly"
OUT = ROOT / "документы" / "images" / "bench" / "assembly-leg-slow-labeled.mp4"
FONT = "C\\:/Windows/Fonts/segoeui.ttf"
FONT_BOLD = "C\\:/Windows/Fonts/segoeuib.ttf"


def escape(text):
    return text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace("%", "\\%")


def filters(timeline):
    result = ["scale=1920:1080:flags=lanczos"]
    for label in timeline["labels"]:
        start = (label["start"] - 1) / timeline["fps"]
        end = label["end"] / timeline["fps"]
        enable = f"between(t,{start:.5f},{end:.5f})"
        result.append(f"drawbox=x=48:y=42:w=1430:h=132:color=0x101820@0.80:t=fill:enable='{enable}'")
        result.append(f"drawtext=fontfile='{FONT_BOLD}':text='{escape(label['title'])}':x=72:y=57:fontsize=42:fontcolor=white:enable='{enable}'")
        result.append(f"drawtext=fontfile='{FONT}':text='{escape(label['detail'])}':x=72:y=113:fontsize=29:fontcolor=0xE8F0F5:enable='{enable}'")
    return result


def main():
    timeline = json.loads((WORK / "assembly_steps.json").read_text(encoding="utf-8"))
    labels = timeline["labels"]
    assert len(labels) == 35, f"Подписей {len(labels)}, ожидалось 35"
    assert labels[0]["start"] == 1 and labels[-1]["end"] == timeline["frame_end"]
    for previous, current in zip(labels, labels[1:]):
        assert current["start"] == previous["end"] + 1, (previous, current)
    expected = WORK / "frames720" / f"frame_{timeline['frame_end']:04d}.jpg"
    assert expected.is_file(), f"Нет последнего кадра {expected}"
    graph = ",\n".join(filters(timeline))
    (WORK / "labels.ffscript").write_text(graph, encoding="utf-8")
    command = [
        "ffmpeg", "-y", "-framerate", str(timeline["fps"]), "-start_number", "1",
        "-i", str(WORK / "frames720" / "frame_%04d.jpg"), "-filter_complex", graph,
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", "-an", str(OUT),
    ]
    subprocess.run(command, check=True)
    print(OUT)


if __name__ == "__main__":
    main()
