from pathlib import Path
import textwrap
import wave
from PIL import Image, ImageDraw, ImageFont

ROOT = Path('/home/ubuntu/ai-chatbot-challenge')
OUT = ROOT / 'video_frames'
OUT.mkdir(exist_ok=True)
W, H = 1280, 720
BG, PANEL, TEXT, MUTED, BLUE, MINT, RED = '#07111f', '#10233b', '#eff6ff', '#9fb4ce', '#60a5fa', '#5eead4', '#fca5a5'
try:
    title = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 42)
    body = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 27)
    mono = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 22)
    mono_bold = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 22)
except OSError:
    title = body = mono = mono_bold = ImageFont.load_default()

def wrap(draw, text, x, y, font, fill, width=73, step=8):
    for para in text.split('\n'):
        for line in textwrap.wrap(para, width=width) or ['']:
            draw.text((x, y), line, font=font, fill=fill)
            y += font.size + step
        y += 7

def slide(number, heading, subheading, left_label, left, right_label, right):
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 96), fill='#102947')
    d.text((42, 22), heading, font=title, fill=TEXT)
    d.text((42, 112), subheading, font=body, fill=MUTED)
    d.rounded_rectangle((42, 184, 612, 656), radius=18, fill=PANEL, outline='#274767', width=2)
    d.rounded_rectangle((668, 184, 1238, 656), radius=18, fill=PANEL, outline='#274767', width=2)
    d.text((72, 215), left_label, font=mono_bold, fill=BLUE)
    d.text((698, 215), right_label, font=mono_bold, fill=MINT)
    wrap(d, left, 72, 270, mono, TEXT, 38, 7)
    wrap(d, right, 698, 270, mono, TEXT, 38, 7)
    d.text((1160, 35), f'{number}/6', font=mono, fill=MINT)
    return im

slides = [
    ('Context Chat', 'Secure AI chatbot walkthrough', 'FLOW', 'Browser UI\n\nUser types a message\nFull history stays in session\nFrontend calls only /chat', 'SERVER', 'Express backend\n\nValidates messages\nCalls OpenRouter\nReturns assistant text'),
    ('Security Boundary', 'The provider credential never reaches the browser', 'NEVER IN FRONTEND', 'No API key in\nindex.html\nscript.js\nor any shipped asset', 'BACKEND ONLY', 'process.env.OPENROUTER_API_KEY\n\nAuthorization: Bearer <key>\n\nSecret stays in .env'),
    ('Conversation Context', 'Every request includes the complete messages array', 'FIRST MESSAGE', '{ role: user,\n  content: What is JavaScript? }', 'FOLLOW-UP', 'user → assistant → user\n\nThe model sees the earlier\nquestion before answering the\nfollow-up.'),
    ('Backend Contract', 'The /chat route validates and translates provider errors safely', 'REQUEST', 'POST /chat\n\n{ messages: [...] }\n\n400 for invalid input\n503 when key is missing', 'PROVIDER CALL', 'model: openai/gpt-4o-mini\nmessages: full history\n\n502 for provider failures'),
    ('Fallback Plan', 'The application plumbing stays stable when the provider changes', 'OPENROUTER', 'URL: /api/v1/chat/completions\nModel: openai/gpt-4o-mini\nKey: OPENROUTER_API_KEY', 'GEMINI', 'Change base URL to the\nGemini OpenAI-compatible URL\nand change the model name.\nFrontend stays unchanged.'),
    ('Verification', 'The repository includes a reproducible smoke test and public demo', 'PASSED', 'npm install\nnpm test\n\nValidation, health, frontend\nhosting, missing-key safety', 'PUBLIC DEMO', 'https://3100-ijht42efkm8olqr1lnmhy-2f5d8a99.sg1.manus.computer\n\nREADME explains deployment\nand secret configuration.'),
]
with wave.open(str(ROOT / 'video_narration.wav'), 'rb') as wav:
    seconds = wav.getnframes() / wav.getframerate()
per = max(8, seconds / len(slides))
for i, data in enumerate(slides, 1):
    slide(i, *data).save(OUT / f'slide_{i:02d}.png')
(OUT / 'duration.txt').write_text(f'{per:.3f}\n')
print(f'{seconds:.2f}s narration; {per:.2f}s per frame')
