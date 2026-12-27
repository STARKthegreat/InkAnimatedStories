"""Rendered frames + the film's own captions and sound -> mp4. python3 join.py FRAMES OUT.mp4 [crf]"""
import sys, os, json, subprocess
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, ".."); sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(R, "src"))
from PIL import Image
import engine, film
CH = engine.caption_chunks(json.load(open(os.path.join(R, "audio", "words.json")))); N = 2037
def one(F): return engine.burn_caption(Image.open(f"{sys.argv[1]}/f{F:05d}.png").convert("RGB"), F / 30, CH, y=film.CAPY[film.cut_of(F) - 1]).tobytes()
if __name__ == "__main__":
    crf = sys.argv[3] if len(sys.argv) > 3 else "18"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-i", os.path.join(R, "audio", "final_mix.wav"), "-t", str(N / 30), "-c:v", "libx264", "-crf", crf, "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sys.argv[2]], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(one, range(N), 8): p.stdin.write(b)
    p.stdin.close(); sys.exit(p.wait())
