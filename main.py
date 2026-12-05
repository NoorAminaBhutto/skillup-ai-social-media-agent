import argparse, base64, csv, json, os, sys, uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field, ValidationError

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / '.env')
MODEL = os.getenv('GROQ_MODEL', 'openai/gpt-oss-120b')
QUEUE = ROOT / 'outputs' / 'approval_queue.csv'

class Drafts(BaseModel):
    linkedin: str = Field(min_length=1)
    x: str = Field(min_length=1, max_length=279)
    instagram: str = Field(min_length=1)

def brand():
    return json.loads((ROOT / 'brand.json').read_text(encoding='utf-8'))

def prompt(idea, b):
    return f"""You write for {b['name']}.
Audience: {b['audience']}
Purpose: {b['purpose']}
Voice: {b['voice']}
Avoid these words/claims: {', '.join(b['avoid'])}
Preferred call to action: {b['call_to_action']}
Idea: {idea}
Write distinct LinkedIn, X and Instagram drafts with the same central idea. LinkedIn: professional, a few short paragraphs. X: concise and strictly fewer than 280 characters including spaces. Instagram: friendly caption with relevant hashtags. Do not invent facts, statistics, testimonials or personal experiences. Include a natural call to action. Return only JSON with exactly linkedin, x and instagram string fields."""

def generate(idea):
    key = os.getenv('GROQ_API_KEY')
    if not key:
        raise RuntimeError('GROQ_API_KEY missing. Add it to .env.')
    response = Groq(api_key=key).chat.completions.create(
        model=MODEL,
        messages=[{'role': 'user', 'content': prompt(idea, brand())}],
        temperature=0.6,
        response_format={'type': 'json_object'},
    )
    raw = response.choices[0].message.content
    if not raw:
        raise RuntimeError('Groq returned an empty response.')
    try:
        data = json.loads(raw)
        if set(data) != {'linkedin', 'x', 'instagram'}:
            raise RuntimeError('Expected exactly linkedin, x and instagram keys.')
        return Drafts.model_validate(data)
    except (json.JSONDecodeError, ValidationError) as exc:
        raise RuntimeError(f'Output validation failed: {exc}') from exc

def score(d, b):
    alltext = '\n'.join([d.linkedin, d.x, d.instagram]).lower()
    banned = [w for w in b['avoid'] if w.lower() in alltext]
    return {
        'x_under_280': len(d.x) < 280,
        'linkedin_present': bool(d.linkedin.strip()),
        'instagram_present': bool(d.instagram.strip()),
        'banned_words_absent': not banned,
        'call_to_action_present': b['call_to_action'].lower() in alltext,
        'banned_words_found': banned,
    }

def generate_image(idea, path):
    """Generate an image with Cloudflare Workers AI (FLUX.1 Schnell)."""
    account_id = os.getenv('CLOUDFLARE_ACCOUNT_ID')
    token = os.getenv('CLOUDFLARE_API_TOKEN')
    if not account_id or not token:
        raise RuntimeError('Cloudflare credentials missing. Add CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN to .env.')

    b = brand()
    image_prompt = (
        f"Create a clean professional square social media visual for {b['name']}, "
        f"an education and technology learning initiative. Topic: {idea}. "
        "Modern blue and white palette, student-friendly, polished editorial design. "
        "No logos, no fake statistics, no watermark, and no readable text."
    )
    url = ('https://api.cloudflare.com/client/v4/accounts/'
           f'{account_id}/ai/run/@cf/black-forest-labs/flux-1-schnell')
    payload = json.dumps({'prompt': image_prompt, 'steps': 4}).encode('utf-8')
    request = Request(url, data=payload, headers={
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json',
    }, method='POST')
    try:
        with urlopen(request, timeout=180) as response:
            data = json.loads(response.read().decode('utf-8'))
    except HTTPError as exc:
        detail = exc.read().decode('utf-8', errors='replace')
        raise RuntimeError(f'Cloudflare image API returned HTTP {exc.code}: {detail[:700]}') from exc
    except URLError as exc:
        raise RuntimeError(f'Could not connect to Cloudflare: {exc.reason}') from exc

    image_b64 = (data.get('result') or {}).get('image')
    if not data.get('success') or not image_b64:
        raise RuntimeError(f'Cloudflare did not return an image: {json.dumps(data.get("errors", data))[:700]}')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(base64.b64decode(image_b64))
    return str(path)

def queue(idea, d, image_path, s):
    QUEUE.parent.mkdir(parents=True, exist_ok=True)
    fresh = not QUEUE.exists()
    request_id = uuid.uuid4().hex[:8]
    fields = ['request_id', 'created_at', 'idea', 'linkedin', 'x', 'instagram', 'image_path', 'checklist_pass', 'status']
    with QUEUE.open('a', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        if fresh:
            writer.writeheader()
        writer.writerow({
            'request_id': request_id,
            'created_at': datetime.now(timezone.utc).isoformat(),
            'idea': idea,
            'linkedin': d.linkedin,
            'x': d.x,
            'instagram': d.instagram,
            'image_path': image_path,
            'checklist_pass': all(s[k] for k in ['x_under_280', 'linkedin_present', 'instagram_present', 'banned_words_absent', 'call_to_action_present']),
            'status': 'PENDING',
        })
    return request_id

def main():
    parser = argparse.ArgumentParser(description='SkillUp AI Social Media Agent')
    parser.add_argument('--idea', required=True, help='One campaign idea or topic')
    parser.add_argument('--image', action='store_true', help='Generate a matching image with Cloudflare Workers AI')
    args = parser.parse_args()
    try:
        drafts = generate(args.idea)
        checklist = score(drafts, brand())
        image_path = 'NOT_GENERATED'
        if args.image:
            stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            image_path = generate_image(args.idea, ROOT / 'outputs' / f'image_{stamp}.jpg')
        request_id = queue(args.idea, drafts, image_path, checklist)
        print('\nDRAFTS GENERATED — NOT PUBLISHED OR SCHEDULED')
        print(json.dumps(drafts.model_dump(), ensure_ascii=False, indent=2))
        print('\nCHECKLIST')
        print(json.dumps(checklist, indent=2))
        print(f'\nApproval request ID: {request_id}')
        print(f'Approval sheet: {QUEUE}')
        print('Review the row in Excel/Google Sheets and set status to APPROVED or REJECTED. Nothing is published automatically.')
    except Exception as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
