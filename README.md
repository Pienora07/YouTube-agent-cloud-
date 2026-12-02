# YouTube Agent (FactoHolic Universe)

Niche: Pakistan mein online earning, freelancing aur AI tools, Urdu mein.

```
topics.json -> script (Claude) -> awaaz (edge-tts) -> stock clips (Pexels) -> 2D character + side panels (Pillow + ffmpeg) -> thumbnail -> [tum review karo] -> upload (YouTube API)
```

## Video kaisi banti hai

- Screen par ek **2D cartoon character** bolta hai: muh awaaz ke hisaab se khulta band hota hai, aankhen jhapakti hain, sir halka hilta hai.
- Har scene mein ek taraf character aur doosri taraf **stock clip ka panel** hota hai. Panel side se andar aata hai
  aur scene ke aakhir mein bahar chala jata hai. Har scene mein character aur panel apni side badalte hain.
- Panel ke neeche chhota label (`on_screen_text`) aata hai. Background ka rang har scene mein badalta hai.
- Character `character.py` mein hai (sirf Pillow se bana, koi bahari image nahi). Rang ya shakal badalni ho
  to wahan ke rang (SKIN, HAIR, KURTA wagaira) badal do.
- Computer sust ho to `.env` mein `VIDEO_WIDTH=1280` aur `VIDEO_HEIGHT=720` likh do, tez banegi.

## Quick start (jugaad)

1. **Windows:** `setup.bat` par double-click. **Linux/Mac:** `bash setup.sh`.
2. Jo `.env` ban jaye usmein `PEXELS_API_KEY` bharo (free). `ANTHROPIC_API_KEY` sirf naye topics ki script
   khud banane ke liye chahiye. Pehle topic ki **script pehle se likhi hui hai** (`script_online_earning_roadmap.json`),
   to pehli video bina Anthropic key ke bhi ban jati hai.
3. `python doctor.py` batata hai ke kya kya baqi hai.
4. `python main.py next` chalao. Video `output/` mein banegi.
5. Video dekho, `creator_todo` wali cheezein jodo, phir `python main.py upload output/<folder>`.

Roz khud chalane ke liye `run_next.bat` ko Task Scheduler mein lagao (neeche dekho).

## Setup (manual)

1. Python 3.10+ aur **ffmpeg** install karo.
2. `pip install -r requirements.txt`
3. `.env.example` ko `.env` naam se copy karo aur keys bharo:
   - `ANTHROPIC_API_KEY`: https://console.anthropic.com
   - `PEXELS_API_KEY`: https://www.pexels.com/api/ (free)
4. Upload ke liye: Google Cloud Console mein project banao, **YouTube Data API v3** enable karo,
   OAuth client (Desktop app) bana kar `client_secret.json` is folder mein rakho.
   Pehli dafa browser mein login poochay ga.

## Istemal

```
python main.py topics                   # queue dekho
python main.py next                     # queue ka agla topic: video banao (upload nahi)
python main.py upload output/<folder>   # review ke baad upload (private)
python main.py auto                     # banao + review ka sawal + upload
python main.py make "apna topic"        # queue ke baghair koi bhi topic
python main.py ideas                    # naye topic ideas
```

Har video `output/<topic>/` mein banti hai: `final.mp4`, `thumbnail.jpg`, `meta.json`.
Video banne par screen par **creator_todo** list aati hai: wo cheezein (apna demo, tajurba, asli screenshot)
upload se pehle khud jodo. Yehi cheez tumhari video ko doosron se alag aur monetization ke layak banati hai.

## Topics queue

`topics.json` mein har topic ka `status` hota hai: `pending`, `made`, `uploaded`.
Naye viral topics add karne ke liye Claude (yahan chat mein) se kaho: "is hafte ke naye topics nikalo",
phir wo `topics.json` mein jorne ke liye tayyar entries de dega.

## Rozana khud chalana (apne computer par)

Ye hissa sirf video **banata** hai, upload nahi karta. Upload tum dekh kar khud karte ho.

**Windows (Task Scheduler):** Action: `python`, Arguments: `main.py next`, Start in: is folder ka path. Trigger: roz ya haftay mein 2 se 3 din.

**Linux/Mac (cron):** `0 9 * * 1,3,5 cd /path/to/youtube_agent && python main.py next`

## Zaroori baatein

- **Upload hamesha private** hota hai. Pehle khud dekho, phir YouTube Studio se public karo.
- YouTube ki monetization policy "inauthentic / mass-produced" content par sakht hai. Sirf stock clips aur
  AI awaaz wali videos is zumre mein aa sakti hain. Review karo, creator_todo jodo, apna tajurba dalo.
- Script jhoote dawe ("roz 5000 kamao", "guaranteed") nahi likhti. Tum bhi video mein aisa kuch mat kehna.
- AI se bani awaaz/visuals ke liye code mein `containsSyntheticMedia` already on hai.
- YouTube API ka default quota roz sirf kuch uploads (taqreeban 6) allow karta hai.
- Pexels ki license free istemal deti hai, lekin unki shartein ek dafa parh lo.

## Agay kya jorna hai

- Captions/subtitles, background music (copyright-free)
- Apni screen recording ko video mein jorna (sab se bara farq yahi dalega)
- Comments ke jawab dene ka alag step
