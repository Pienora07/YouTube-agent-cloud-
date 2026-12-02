# Cloud agent (sirf phone se)

GitHub ka free server tumhare liye video banata hai. Tumhain phone se sirf download karna hota hai.
Ek dafa setup, phir roz khud chalta hai (Somwar, Budh, Jumma subah 9 baje) ya jab chaho "Run" dabao.

## Setup (sirf ek baar, taqreeban 15 minute)

1. **github.com** par free account banao.
2. **New repository** banao. Naam kuch bhi, aur **Private** zaroor chuno (warna sab dekh saken ge).
3. Phone ka browser **"Desktop site"** par karo. Repo mein **Add file > Upload files** dabao aur
   `youtube_agent` folder ki **saari files** chuno (zip pehle Files app se unzip kar lo):
   `.py` files, `topics.json`, `script_online_earning_roadmap.json`, `requirements.txt`.
   Phir **Commit changes** dabao.
4. Workflow file banao: **Add file > Create new file**. Naam ki jagah ye likho (slash ke saath):
   `.github/workflows/make_video.yml`
   Phir `make_video.yml` ka poora text copy paste karo aur **Commit changes**.
5. **Settings > Secrets and variables > Actions > New repository secret** mein:
   - `PEXELS_API_KEY` (pexels.com/api se free)
   - `ANTHROPIC_API_KEY` (sirf naye topics ki script ke liye. Pehli video ke liye zaroori nahi, magar
     secret bana do, khali value bhi chalegi)

## Video banana

- **Actions** tab > **Video Banao** > **Run workflow**. Topic khali chhor do to queue ka agla topic banega,
  ya apna topic likh do. 10 se 20 minute lagte hain.
- Khatam hone par **Releases** mein ek **Draft** ayega (sirf tumhe nazar ata hai). Us mein `final.mp4`,
  `thumbnail.jpg`, title, description aur `creator_todo` hoga.
- Download karo, `creator_todo` ki cheezein jodo, phir **YouTube Studio app** se upload karo (pehle Private).

## Dhyan rakho

- Free account par private repo ko mahine mein 2000 minute milte hain. Ek video taqreeban 10 se 20 minute leti hai.
- Awaaz Microsoft ke free edge-tts se banti hai. Cloud IPs par kabhi kabhi ye mana kar deta hai. Code khud
  4 dafa koshish karta hai. Phir bhi nakam ho to Actions ka log mujhe bhej do.
- Naye topics `topics.json` mein add karo (GitHub par us file ko edit kar sakte ho) ya mujhse kaho.
- YouTube par upload khud nahi hota. Ye jaan bujh kar hai, taake tum dekh kar upload karo.
