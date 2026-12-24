"""Builds the food pages in /calories from foods.txt and USDA SR Legacy.
Run: python3 tools/build_foods.py <folder with the unzipped USDA csv files>
Data: https://fdc.nal.usda.gov/download-datasets (SR Legacy, public domain).
"""
import csv, html, json, os, re, sys
from urllib.parse import quote
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(ROOT, 'calories')
SRC = sys.argv[1]; SITE = 'https://inoutcc.app'; e = html.escape
NUT = {'1008': 'kcal', '1003': 'p', '1005': 'c', '1004': 'f', '1079': 'fib', '2000': 'sug', '1063': 'sug'}
GROUPS = [('Fruit', 'banana apple orange strawberries blueberries grapes mango pineapple watermelon avocado'),
 ('Eggs and dairy', 'egg egg-white boiled-egg scrambled-eggs greek-yogurt cottage-cheese milk cheddar-cheese butter'),
 ('Meat and fish', 'chicken-breast chicken-thigh turkey-breast ground-beef bacon salmon tuna shrimp'),
 ('Rice, pasta and grains', 'white-rice brown-rice pasta quinoa couscous oatmeal'),
 ('Bread and breakfast', 'white-bread whole-wheat-bread bagel croissant tortilla pancakes'),
 ('Vegetables', 'potato sweet-potato broccoli carrots cucumber'),
 ('Beans and nuts', 'black-beans chickpeas lentils hummus almonds walnuts peanut-butter'),
 ('Extras and takeaway', 'olive-oil honey pizza hamburger french-fries glazed-doughnut dark-chocolate')]

SAY = {'orange': 'an orange', 'apple': 'an apple', 'banana': 'a banana', 'avocado': 'half an avocado', 'egg': 'one egg', 'egg-white': 'two egg whites', 'boiled-egg': 'a boiled egg',
 'scrambled-eggs': 'two scrambled eggs', 'strawberries': 'a cup of strawberries', 'blueberries': 'a cup of blueberries', 'grapes': 'a cup of grapes', 'mango': 'a cup of mango', 'pineapple': 'a cup of pineapple',
 'watermelon': 'a cup of watermelon', 'chicken-breast': '150 grams of chicken breast', 'chicken-thigh': 'a chicken thigh, no skin', 'turkey-breast': '100 grams of turkey breast', 'ground-beef': '100 grams of cooked ground beef',
 'salmon': '150 grams of salmon', 'tuna': 'a can of tuna in water', 'shrimp': '100 grams of shrimp', 'bacon': 'three slices of bacon', 'white-rice': 'a cup of cooked white rice', 'brown-rice': 'a cup of cooked brown rice',
 'pasta': 'a cup of cooked spaghetti', 'quinoa': 'a cup of cooked quinoa', 'couscous': 'a cup of cooked couscous', 'oatmeal': 'a cup of oatmeal', 'white-bread': 'two slices of white bread',
 'whole-wheat-bread': 'two slices of whole wheat bread', 'bagel': 'a plain bagel', 'croissant': 'a croissant', 'tortilla': 'an eight inch flour tortilla', 'pancakes': 'three pancakes', 'potato': 'a medium baked potato',
 'sweet-potato': 'a medium sweet potato', 'french-fries': 'medium fries', 'broccoli': 'a cup of broccoli', 'carrots': 'two carrots', 'cucumber': 'half a cucumber', 'black-beans': 'a cup of black beans',
 'chickpeas': 'half a cup of chickpeas', 'lentils': 'a cup of lentils', 'hummus': 'two tablespoons of hummus', 'almonds': 'an ounce of almonds', 'walnuts': 'an ounce of walnuts', 'peanut-butter': 'two tablespoons of peanut butter',
 'olive-oil': 'a tablespoon of olive oil', 'butter': 'a tablespoon of butter', 'cheddar-cheese': 'an ounce of cheddar', 'greek-yogurt': 'a cup of Greek yogurt', 'cottage-cheese': 'half a cup of cottage cheese',
 'milk': 'a cup of whole milk', 'honey': 'a tablespoon of honey', 'pizza': 'two slices of cheese pizza', 'hamburger': 'a hamburger', 'glazed-doughnut': 'a glazed doughnut', 'dark-chocolate': 'an ounce of dark chocolate'}

def play(campaign):
    ref = f'utm_source=website&utm_medium=food_page&utm_campaign={campaign}'
    return 'https://play.google.com/store/apps/details?id=co.inoutapp.android&amp;referrer=' + quote(ref, safe='')

foods = {}
for line in open(os.path.join(HERE, 'foods.txt'), encoding='utf-8'):
    slug, name, phrase, fid, serv, note, rel = line.rstrip('\n').split('|')
    foods[slug] = dict(slug=slug, name=name, phrase=phrase, id=fid, note=note, rel=rel.split(','),
        serv=[(s.rsplit('=', 1)[0], float(s.rsplit('=', 1)[1])) for s in serv.split(';')], n={})
byid = {f['id']: f for f in foods.values()}
for r in csv.DictReader(open(os.path.join(SRC, 'food_nutrient.csv'))):
    f = byid.get(r['fdc_id']); k = NUT.get(r['nutrient_id'])
    if f and k: f['n'][k] = float(r['amount'])
for r in csv.DictReader(open(os.path.join(SRC, 'food.csv'))):
    if r['fdc_id'] in byid: byid[r['fdc_id']]['usda'] = re.sub(r'\s*\(Includes foods for USDA.*?\)', '', r['description'])
RAW = {'ground-beef': ('174036', '4 oz, raw', 113.0)}  # extra raw-weight row, from its own USDA entry
rawk = {r['fdc_id']: float(r['amount']) for r in csv.DictReader(open(os.path.join(SRC, 'food_nutrient.csv'))) if r['nutrient_id'] == '1008' and r['fdc_id'] in {v[0] for v in RAW.values()}}
grouped = [s for _, g in GROUPS for s in g.split()]
assert sorted(grouped) == sorted(foods), set(grouped) ^ set(foods)

def g(x, d=1): return f'{x:.{d}f}'.rstrip('0').rstrip('.') if d else str(int(x + .5))
def cap(t): return t[:1].upper() + t[1:]
def kc(f, w): return int(f['n']['kcal'] * w / 100 + .5)

def head(title, desc, path, extra=''):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}"/>
  <link rel="canonical" href="{SITE}{path}"/>
  <meta property="og:title" content="{e(title)}"/>
  <meta property="og:description" content="{e(desc)}"/>
  <meta property="og:type" content="website"/>
  <meta property="og:url" content="{SITE}{path}"/>
  <meta property="og:image" content="{SITE}/assets/og.png"/>
  <meta name="twitter:card" content="summary_large_image"/>
  <meta name="theme-color" content="#050507"/>
  <link rel="icon" href="/logo.svg" type="image/svg+xml"/>
  <link rel="preconnect" href="https://fonts.googleapis.com"/>
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
  <link href="https://fonts.googleapis.com/css2?family=Roboto+Flex:opsz,wght@8..144,400..1000&amp;display=swap" rel="stylesheet"/>
  <link rel="stylesheet" href="/calories/foods.css"/>
{extra}</head>
<body>
'''
def nav(c): return f'''  <nav class="top" aria-label="Primary">
    <a class="brand" href="/" aria-label="in/out home"><img src="/logo.svg" alt="" width="28" height="28"/>in/out</a>
    <a class="navlink" href="/calories">All foods</a>
    <a class="pillbtn" href="{play(c)}">Download free</a>
  </nav>
'''
def cta(c, said): return f'''    <aside class="cta">
      <div>
        <h2>Log it by saying it</h2>
        <p>Say “{e(said)}” and in/out adds it to your day. Free on Google Play.</p>
        <a class="btn" href="{play(c)}">Get in/out on Google Play</a>
        <p class="fine">Core tracking is free, with 4 AI food logs a day. More AI logging, photos and the barcode scanner need the subscription.</p>
      </div>
      <img src="/assets/app/home.webp" width="760" height="1465" loading="lazy" alt="in/out home screen with the daily calorie ring"/>
    </aside>
'''
FOOT = '''  <footer><div class="in">
    <span>© 2026 in/out</span>
    <span><a href="/calories">Foods</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a><a href="mailto:inoutsupport@proton.me">Contact</a></span>
  </div></footer>
'''
os.makedirs(OUT, exist_ok=True)
for f in foods.values():
    n = f['n']; lab, w = f['serv'][0]; k = kc(f, w); slug = f['slug']; path = f'/calories/{slug}'; camp = slug.replace('-', '_')
    title = f"Calories in {f['phrase']}: {k} | in/out"
    desc = f"{f['name']}: {k} calories per {lab} ({g(w)} g), {kc(f,100)} per 100 g. Protein, carbs, fat and other serving sizes, from USDA data."
    ld = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "in/out", "item": SITE + '/'},
        {"@type": "ListItem", "position": 2, "name": "Calories in foods", "item": SITE + '/calories'},
        {"@type": "ListItem", "position": 3, "name": f['name'], "item": SITE + path}]})
    rows = f['serv'] + ([] if any(x == 100 for _, x in f['serv']) else [('100 g', 100.0)])
    trs = ''.join(f"<tr><th scope=\"row\">{e(cap(l.replace(', cooked','') if l.startswith('100 g') else l))}</th><td>{'' if l.startswith('100 g') else g(x)+' g'}</td><td><b>{kc(f,x):,}</b></td></tr>" for l, x in rows)
    if slug in RAW:
        i, l, x = RAW[slug]; trs += f'<tr><th scope="row">{l} (FDC ID {i})</th><td>{g(x)} g</td><td><b>{int(rawk[i]*x/100+.5)}</b></td></tr>'
    mac = [('Protein', 'p'), ('Carbs', 'c'), ('Fat', 'f')]
    opt = [('Fiber', 'fib'), ('Sugar', 'sug')]
    macs = ''.join(f'<li><b data-n="{n.get(kk,0)}">{g(n.get(kk,0)*w/100)} g</b><span>{nm}</span></li>' for nm, kk in mac + [o for o in opt if o[1] in n])
    calcm = ' · '.join(f'{nm} {g(n.get(kk,0)*w/100)} g' for nm, kk in mac)
    rel = ''.join(f"<li><a href=\"/calories/{r}\"><span>{e(foods[r]['name'])}</span><b>{kc(foods[r],foods[r]['serv'][0][1])} kcal</b><small>{e(cap(foods[r]['serv'][0][0]))}</small></a></li>" for r in f['rel'])
    page = head(title, desc, path, f'  <script type="application/ld+json">{ld}</script>\n') + nav(camp) + f'''  <main class="content">
    <p class="crumb"><a href="/calories">‹ All foods</a></p>
    <h1>Calories in {e(f['phrase'])}</h1>
    <p class="answer"><strong>{k}</strong> calories<span>{e(cap(lab))}, {g(w)} g</span></p>
    <ul class="macros" aria-label="Macros for {e(lab)}">{macs}</ul>
    <p class="note">{e(f['note'])}</p>

    <h2>Work out your portion</h2>
    <form class="calc" onsubmit="return false">
      <label for="grams">Grams</label>
      <input id="grams" type="number" inputmode="decimal" min="0" max="5000" step="any" value="{g(w)}"/>
      <output for="grams" id="out" aria-live="polite">{k} kcal</output>
    </form>
    <p class="calcm" id="calcm">{calcm}</p>

    <h2>By serving size</h2>
    <table><thead><tr><th scope="col">Serving</th><th scope="col">Weight</th><th scope="col">Calories</th></tr></thead><tbody>{trs}</tbody></table>

    <h2>Related foods</h2>
    <ul class="rel">{rel}</ul>

{cta(camp, SAY[slug])}
    <p class="src">Source: USDA FoodData Central, SR Legacy, “{e(f['usda'])}” (FDC ID {f['id']}). Values are averages and real food varies, so check the label on packaged food. General information, not medical advice.</p>
  </main>
''' + FOOT + f'''  <script>
    (function () {{
      var i = document.getElementById('grams'), o = document.getElementById('out'), c = document.getElementById('calcm'), m = {json.dumps([[a, n.get(b,0)] for a, b in mac])};
      i.addEventListener('input', function () {{
        var v = parseFloat(i.value);
        v = v >= 0 ? Math.min(v, 5000) : 0;
        o.textContent = Math.round({n['kcal']} * v / 100) + ' kcal';
        c.textContent = m.map(function (x) {{ return x[0] + ' ' + (Math.round(x[1] * v / 10) / 10) + ' g'; }}).join(' · ');
      }});
    }})();
  </script>
</body>
</html>
'''
    open(os.path.join(OUT, slug + '.html'), 'w', encoding='utf-8').write(page)

secs = ''
for nm, gs in GROUPS:
    li = ''.join(f"<li><a href=\"/calories/{s}\"><span>{e(foods[s]['name'])}</span><b>{kc(foods[s],foods[s]['serv'][0][1])} kcal</b><small>{e(cap(foods[s]['serv'][0][0]))}</small></a></li>" for s in gs.split())
    secs += f'    <section><h2>{nm}</h2><ul class="rel">{li}</ul></section>\n'
idx = head(f'Calories in {len(foods)} common foods | in/out', f'Calories and serving sizes for {len(foods)} everyday foods, from bananas to pizza, using USDA data. Search the list or work out your own portion.', '/calories') + nav('food_index') + f'''  <main class="content wide">
    <h1>Calories in common foods</h1>
    <p class="lead">{len(foods)} everyday foods with real serving sizes from USDA data. Open one to work out your own portion.</p>
    <label class="sr" for="q">Search foods</label>
    <input id="q" class="search" type="search" placeholder="Search foods" autocomplete="off"/>
    <p id="none" class="note" hidden>That food isn’t on the list yet.</p>
{secs}
{cta('food_index', 'two eggs and toast')}
    <p class="src">Source: USDA FoodData Central, SR Legacy. General information, not medical advice.</p>
  </main>
''' + FOOT + '''  <script>
    (function () {
      var q = document.getElementById('q'), none = document.getElementById('none');
      q.addEventListener('input', function () {
        var t = q.value.trim().toLowerCase(), any = false;
        document.querySelectorAll('main section').forEach(function (s) {
          var n = 0;
          s.querySelectorAll('li').forEach(function (l) { var ok = l.querySelector('span').textContent.toLowerCase().indexOf(t) > -1; l.hidden = !ok; if (ok) n++; });
          s.hidden = !n; if (n) any = true;
        });
        none.hidden = any;
      });
    })();
  </script>
</body>
</html>
'''
open(os.path.join(ROOT, 'calories.html'), 'w', encoding='utf-8').write(idx)
urls = ['/', '/calories'] + [f'/calories/{s}' for s in grouped] + ['/privacy', '/terms', '/delete-account']
open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
for s in grouped: f = foods[s]; print(f"{s:20}{f['serv'][0][0]:28}{kc(f,f['serv'][0][1]):5} | {f['n']['kcal']:.0f}/100g | {f['usda'][:70]}")
