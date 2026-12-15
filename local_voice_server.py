"""Loopback-only Mandarin transcription for the local interview trainer on macOS."""
from array import array
import io
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import sys
import time
import wave
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore

from local_resume import PDF_LIMIT, extract_pdf, generate_questions

HOST = "127.0.0.1"
PORT = 8766
ORIGINS = {"http://127.0.0.1:8765", "http://localhost:8765"}
MAX_WAV_SIZE = 10 * 1024 * 1024
SPEECH_PROGRAM = Path(__file__).with_name("local_voice.swift")
SPEECH_SLOT = BoundedSemaphore(1)


def split_recording(audio):
    with wave.open(io.BytesIO(audio), "rb") as source:
        rate = source.getframerate()
        if source.getnchannels() != 1 or source.getsampwidth() != 2 or not 8000 <= rate <= 48000:
            raise ValueError("Expected mono PCM16 audio")
        pcm = source.readframes(source.getnframes())
    samples = array("h", pcm)
    if sys.byteorder == "big":
        samples.byteswap()
    position = 0
    previous_overlap = False
    step = max(1, rate // 20)
    while position < len(samples):
        remaining = len(samples) - position
        if remaining <= 21 * rate:
            yield rate, pcm[position * 2:], previous_overlap
            break
        # Pick a quiet 200 ms window near the desired boundary.
        first = position + 16 * rate
        last = min(position + 21 * rate, len(samples) - rate // 5)
        window = rate // 10
        candidates = range(first, last + 1, step)
        boundary = min(candidates, key=lambda cut: (
            sum(abs(sample) for sample in samples[cut - window:cut + window]),
            abs(cut - (position + 19 * rate)),
        ))
        around = samples[boundary - window:boundary + window]
        quiet = max(map(abs, around), default=0) <= 380
        # A continuous sentence may have no pause. Keep context on both sides.
        padding = 0 if quiet else rate // 2
        yield rate, pcm[position * 2:(boundary + padding) * 2], previous_overlap
        position = boundary - padding
        previous_overlap = not quiet


def join_transcript(previous, next_text, overlaps):
    if not previous:
        return next_text
    if overlaps:
        longest = min(18, len(previous), len(next_text))
        for size in range(longest, 1, -1):
            if previous[-size:] == next_text[:size]:
                return previous + next_text[size:]
        # Preserve both candidates if recognition differs at the cut.
        return previous + next_text
    return previous + ("。" if previous[-1] not in "。？！；.!?" else "") + next_text


def transcribe_recording(audio, directory):
    transcript = ""
    missing = []
    unavailable = False
    total = 0
    deadline = time.monotonic() + 85
    file = Path(directory) / "segment.wav"
    for total, (rate, frames, overlaps) in enumerate(split_recording(audio), 1):
        with wave.open(str(file), "wb") as output:
            output.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            output.writeframes(frames)
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            missing.append(total)
            continue
        try:
            response = subprocess.run(
                ["/usr/bin/swift", str(SPEECH_PROGRAM), str(file)],
                capture_output=True, text=True, timeout=min(18, remaining), check=False,
            )
        except subprocess.TimeoutExpired:
            missing.append(total)
            continue
        text = response.stdout.strip() if response.returncode == 0 else ""
        if text:
            transcript = join_transcript(transcript, text, overlaps and total - 1 not in missing)
        else:
            missing.append(total)
            unavailable = unavailable or response.returncode == 3
    return transcript, total, missing, unavailable


class VoiceHandler(BaseHTTPRequestHandler):
    def allowed_origin(self):
        return self.headers.get("Origin") in ORIGINS

    def reply(self, code, payload=None):
        data = b"" if payload is None else json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(code)
        if self.allowed_origin():
            self.send_header("Access-Control-Allow-Origin", self.headers["Origin"])
            self.send_header("Vary", "Origin")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if data:
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def do_OPTIONS(self):
        if not self.allowed_origin() or self.path not in {"/transcribe", "/resume/extract", "/resume/generate"}:
            self.reply(403)
            return
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", self.headers["Origin"])
        self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Methods", "POST")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path != "/health":
            self.reply(404)
        elif not self.allowed_origin():
            self.reply(403)
        else:
            self.reply(200, {"service": "ai-pm-macos-voice"})

    def do_POST(self):
        if not self.allowed_origin():
            self.reply(403)
            return
        if self.path in {"/resume/extract", "/resume/generate"}:
            self.handle_resume()
            return
        if self.path != "/transcribe":
            self.reply(403)
            return
        try:
            size = int(self.headers.get("Content-Length", ""))
        except ValueError:
            size = 0
        if not 44 < size <= MAX_WAV_SIZE or self.headers.get_content_type() != "audio/wav":
            self.reply(400, {"error": "invalid-audio"})
            return
        if not SPEECH_SLOT.acquire(blocking=False):
            self.reply(429, {"error": "busy"})
            return
        try:
            self.connection.settimeout(15)
            audio = self.rfile.read(size)
            if len(audio) != size or audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
                self.reply(400, {"error": "invalid-audio"})
                return
            with TemporaryDirectory(prefix="ai-pm-voice-") as temporary:
                transcript, count, missing, unavailable = transcribe_recording(audio, temporary)
            if transcript:
                self.reply(200, {"text": transcript, "segments": count, "missingSegments": missing})
            else:
                self.reply(422, {"error": "voice-unavailable" if unavailable else "no-transcript"})
        except (ValueError, EOFError, wave.Error):
            self.reply(400, {"error": "invalid-audio"})
        except (TimeoutError, subprocess.TimeoutExpired):
            self.reply(504, {"error": "timeout"})
        except OSError:
            self.reply(503, {"error": "voice-unavailable"})
        finally:
            SPEECH_SLOT.release()


    def handle_resume(self):
        extracting = self.path == "/resume/extract"
        expected_type = "application/pdf" if extracting else "application/json"
        limit = PDF_LIMIT if extracting else 65536
        try:
            size = int(self.headers.get("Content-Length", ""))
        except ValueError:
            size = 0
        if not 0 < size <= limit or self.headers.get_content_type() != expected_type:
            self.reply(400, {"error": "invalid-pdf" if extracting else "invalid-excerpt"})
            return
        try:
            self.connection.settimeout(15)
            data = self.rfile.read(size)
            if len(data) != size:
                self.reply(400, {"error": "invalid-request"})
                return
            code, result = extract_pdf(data) if extracting else generate_questions(json.loads(data))
            self.reply(code, result)
        except (TimeoutError, subprocess.TimeoutExpired):
            self.reply(504, {"error": "request-timeout"})
        except (UnicodeError, ValueError):
            self.reply(400, {"error": "invalid-request"})
        except OSError:
            self.reply(503, {"error": "local-service-error"})


if __name__ == "__main__":
    with ThreadingHTTPServer((HOST, PORT), VoiceHandler) as server:
        print(f"Local Mandarin voice service at http://{HOST}:{PORT}", flush=True)
        server.serve_forever()
