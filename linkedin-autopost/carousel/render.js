// Render a LinkedIn carousel: node carousel/render.js <post.json> <out_base> [photo.jpg]
// Writes <out_base>-01.png ... (1080x1350) and prints their paths as JSON. Run `npm install` in carousel/ once (fonts).
// post.json: the post (theme, label, date, slides) as described in ../PROFILE_RULES.md. Image paths are relative to linkedin-autopost/.
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const [postPath, outBase, photo] = process.argv.slice(2);
  const root = path.resolve(__dirname, '..');
  const post = JSON.parse(fs.readFileSync(postPath, 'utf8'));
  const abs = p => (!p || /^(file|https?|data):/.test(p)) ? p : 'file://' + path.resolve(root, p);
  post.avatar = abs(photo || 'assets/deep-dalal-fund-manager.jpg');
  post.cutout = abs('assets/deep-cutout.png');
  for (const s of post.slides) {
    if (s.logos) s.logos = s.logos.map(abs);
    if (s.logo) s.logo = abs(s.logo);
    if (s.image) s.image = abs(s.image);
    for (const k of ['a', 'b']) if (s[k] && s[k].logo) s[k].logo = abs(s[k].logo);
  }
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await page.addInitScript(d => { window.POST = d; }, post);
  await page.goto('file://' + path.join(__dirname, 'carousel.html'));
  await page.waitForFunction(() => window.READY);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  const slides = await page.$$('section.slide');
  const out = [];
  for (let i = 0; i < slides.length; i++) {
    const f = `${outBase}-${String(i + 1).padStart(2, '0')}.png`;
    await slides[i].screenshot({ path: f });
    out.push(f);
  }
  await browser.close();
  console.log(JSON.stringify(out));
})().catch(e => { console.error(e.message); process.exit(1); });
