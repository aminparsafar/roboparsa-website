"""Generate the static Pages site with Python 3 (no dependencies)."""
from html import escape
from pathlib import Path
import argparse
import json
import re

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--model', help='Repository-relative path to the verified GLB model')
parser.add_argument('--url', default=f"https://{(root / 'CNAME').read_text().strip()}/")
options = parser.parse_args()
base = options.url.rstrip('/') + '/'
if options.model:
    path = Path(options.model)
    if path.is_absolute() or '..' in path.parts or path.suffix != '.glb' or not (root / path).is_file():
        parser.error('Provide a verified .glb file in the repository')
    if not (root / 'assets/model-viewer.min.js').is_file():
        parser.error('Add the licensed model-viewer bundle at assets/model-viewer.min.js')

source = (root / 'scripts/product-source.inc').read_text()
routes = {
    '': 'خانه', 'products/': 'محصولات', 'products/rp-01/': 'معرفی RP-01',
    'learn/': 'آموزش', 'developers/': 'توسعه‌دهندگان', 'lab/': 'آزمایشگاه',
    'downloads/': 'دانلود', 'journal/': 'مجله', 'manual/': 'دفترچه', 'about/': 'درباره ما', 'support/': 'پشتیبانی',
}

def link(path, label, style=''):
    return f'<a href="@/{path}"{f" class={style}" if style else ""}>{label}</a>'

def cards(items):
    return '<div class="cards">' + ''.join(f'<article><div><h3>{title}</h3><p>{body}</p></div></article>' for title, body in items) + '</div>'

def section(title, content, id=''):
    return f'<section class="section" id="{id}"><h2>{title}</h2>{content}</section>' if id else f'<section class="section"><h2>{title}</h2>{content}</section>'

def faq(items):
    return '<div class="faq">' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in items) + '</div>'

def page(route, title, description, body, raw=False, schema='WebPage'):
    up = '../' * route.count('/') or './'
    if route == '404.html':
        up = base
    url = base + route
    heading = title if not route else f'{title} | ROBO PARSA'
    nav = ''.join(f'<a href="@/{path}"' + (' aria-current="page"' if path == route else '') + f'>{label}</a>'
                  for path, label in routes.items() if path != 'products/rp-01/')
    footer = ''.join(link(path, label) for path, label in routes.items() if path) + '<a href="https://t.me/roboparsa" target="_blank" rel="noopener noreferrer">تلگرام</a><a href="https://www.instagram.com/roboparsa/" target="_blank" rel="noopener noreferrer">اینستاگرام</a>'
    data = {'@context': 'https://schema.org', '@type': schema, 'name': title, 'description': description, 'url': url, 'inLanguage': 'fa'}
    if schema == 'Product':
        data.update(brand={'@type': 'Brand', 'name': 'ROBO PARSA'}, model='RP-01', image=base + 'assets/rp-01-1200.webp')
    elif schema == 'WebSite':
        data.update(publisher={'@type': 'Organization', 'name': 'ROBO PARSA', 'logo': base + 'assets/logo.webp'})
    seo = '<meta name="robots" content="noindex">' if route == '404.html' else f'''<link rel="canonical" href="{url}">
  <meta property="og:type" content="website"><meta property="og:locale" content="fa_IR"><meta property="og:site_name" content="ROBO PARSA">
  <meta property="og:title" content="{escape(heading)}"><meta property="og:description" content="{escape(description)}">
  <meta property="og:url" content="{url}"><meta property="og:image" content="{base}assets/rp-01-1200.webp">
  <script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'''
    main = body if raw else f'<div class="shell"><div class="page-intro"><h1>{title}</h1><p>{description}</p></div>{body}</div>'
    document = f'''<!doctype html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(heading)}</title><meta name="description" content="{escape(description)}"><meta name="theme-color" content="#111214">
  {seo}
  <link rel="icon" type="image/webp" href="@/assets/logo.webp">
  <link rel="preload" href="@/assets/vazirmatn.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="@/styles.css"><script src="@/assets/site.js" defer></script>
</head>
<body>
  <a class="skip" href="#main">رفتن به محتوا</a>
  <header class="header"><div class="shell header-inner">
    <a class="brand" href="@/"><img src="@/assets/logo.webp" alt="ROBO PARSA" width="440" height="197"></a>
    <button class="menu" type="button" aria-expanded="false" aria-controls="primary-nav" hidden>منو</button>
    <nav id="primary-nav" aria-label="منوی اصلی">{nav}</nav>
  </div></header>
  <main id="main">{main}</main>
  <footer class="shell footer"><bdi>ROBO PARSA</bdi><nav aria-label="منوی پایین صفحه">{footer}</nav><a href="#main">بازگشت به بالا ↑</a></footer>
{source[source.index('  <dialog'):len(source)] if 'data-gallery' in body else ''}
</body>
</html>
'''
    output = root / (route if route.endswith('.html') else route + 'index.html')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(document.replace('@/', up))

hero = re.search(r'<section class="shell hero".*?</section>', source, re.S)[0]
hero = hero.replace('assets/', '@/assets/').replace('#features', '@/products/rp-01/#features').replace('#development', '@/lab/').replace('<a class="button" href="#development">امکانات توسعه</a>', '<a class="button" href="#development">امکانات توسعه</a><a class="button primary" href="https://www.digikala.com/product/dkp-23511540/" target="_blank" rel="noopener noreferrer">خرید RP-01 از دیجی‌کالا ↗</a>')
home_cards = [('محصولات', 'بازوی رباتیک آموزشی RP-01'), ('آموزش', 'از راه‌اندازی تا ضبط و بازپخش حرکت'), ('توسعه‌دهندگان', 'معماری کنترل و نمونه‌کد آموزشی'), ('آزمایشگاه', 'پروژه‌های رباتیک و شبیه‌ساز تعاملی'), ('دانلود', 'راهنمای شروع و فایل‌های آموزشی'), ('مجله', 'مقاله‌های کوتاه برای یادگیری عملی')]
hero = hero.replace('<h1 id="hero-title" dir="ltr">ROBO <em>PARSA</em></h1>', '<h1 id="hero-title">بازوی رباتیک آموزشی ۵ محور با کنترل تحت وب و Wi-Fi</h1>')
page('', 'خرید بازوی رباتیک آموزشی RP-01 | کنترل تحت وب و ESP32 - روبوپارسا', 'خرید و ساخت بازوی رباتیک آموزشی RP-01 روبوپارسا مجهز به کنترلر ESP32، درایور PCA9685، قابلیت ضبط و بازپخش حرکت و سورس‌کد اپن‌سورس برای دانش‌آموزان و دانشجویان.', hero + '<div class="shell">' + section('محصول، آموزش و توسعه', cards([(link(path, title), desc) for (title, desc), path in zip(home_cards, ('products/', 'learn/', 'developers/', 'lab/', 'downloads/', 'journal/'))])) + '</div>', True, 'WebSite')

catalog = '''<article class="catalog-card"><img src="@/assets/rp-01-640.webp" alt="بازوی فیروزه‌ای RP-01 با گیره زرد" width="640" height="640"><div><h2><bdi>RP-01</bdi></h2><p>بازوی آموزشی با کنترل تحت وب، پنج محور حرکتی، گیره و قابلیت ضبط و بازپخش حرکت.</p><a class="button primary" href="@/products/rp-01/">مشاهده محصول</a><a class="button" href="https://www.digikala.com/product/dkp-23511540/" target="_blank" rel="noopener noreferrer">خرید از دیجی‌کالا ↗</a></div></article>'''
page('products/', 'محصولات', 'بازوهای رباتیک آموزشی و توسعه‌پذیر ROBO PARSA را بررسی کنید.', catalog, schema='CollectionPage')

def old_section(id):
    pattern = rf'<section id="{id}".*?</section>'
    return re.search(pattern, source, re.S)[0].replace('assets/', '@/assets/').replace('class="shell section', 'class="section')

mechanics = section('ساختار قطعات و درگاه‌ها', '''
<div class="split"><div><img class="technical-photo" src="@/assets/rp-01-electronics.webp" alt="برد کنترل و درایور سروو داخل پایه" width="600" height="600" loading="lazy"></div>
<div class="faq">
<details open><summary>پایه و شانه</summary><p>پایه مجموعه کنترل را نگه می‌دارد. اتصال شانه بازو را به پایه متصل می‌کند و بازو را بالا و پایین می‌برد.</p></details>
<details><summary>آرنج، مچ و گیره</summary><p>آرنج زاویه بین بازوها را تغییر می‌دهد. مچ جهت گیره را تنظیم می‌کند و گیره جسم را می‌گیرد یا رها می‌کند.</p></details>
<details><summary>ESP32 و PCA9685</summary><p>کنترلر فرمان‌ها را پردازش می‌کند و درایور سیگنال کنترلی سرووها را می‌سازد.</p></details>
<details><summary>درگاه‌های روی پایه</summary><p>عکس نمای ایستاده در گالری، محل درگاه‌ها را نشان می‌دهد. کاربری هر درگاه را از برچسب نسخهٔ دستگاه بررسی کنید.</p></details>
</div></div><p>این بخش اجزا را روی عکس دستگاه معرفی می‌کند. نمای انفجاری به فایل مونتاژ نیاز دارد.</p>''', 'parts')

specs = section('مشخصات فنی', '''<table class="technical-table"><caption>مشخصات مدل RP-01</caption><tbody>
<tr><th scope="row">کنترلر</th><td><bdi>ESP32</bdi></td></tr>
<tr><th scope="row">درایور سروو</th><td><bdi>PCA9685</bdi></td></tr>
<tr><th scope="row">حرکت</th><td>پنج محور حرکتی و گیره</td></tr>
<tr><th scope="row">ارتباط</th><td>رابط تحت وب روی <bdi>Wi-Fi</bdi></td></tr>
<tr><th scope="row">کنترل حرکت</th><td>کنترل مفصل‌ها، <bdi>HOME</bdi>، ضبط و بازپخش</td></tr><tr><th scope="row">سرووها</th><td>۳ عدد MG996R، دو عدد SG92R و یک عدد MG90S (طبق دفترچه)</td></tr><tr><th scope="row">تغذیه معرفی‌شده</th><td>آداپتور DC، 6V 3A</td></tr><tr><th scope="row">ابعاد درج‌شده در دفترچه</th><td>ارتفاع ۵۳۲ و عرض ۳۶۰ میلی‌متر</td></tr>
</tbody></table>''', 'specs')

viewer = '<p>شماتیک بالا جهت حرکت مفصل‌ها را نشان می‌دهد. نمایش سه‌بعدی و ترسیم محدوده در مقیاس واقعی به مدل و اندازه‌گیری نسخهٔ دستگاه نیاز دارد.</p>'
if options.model:
    viewer = f'''<div class="model-frame"><model-viewer src="@/{escape(options.model)}" poster="@/assets/rp-01-640.webp" loading="lazy"
    camera-controls touch-action="pan-y" alt="مدل سه‌بعدی بازوی RP-01"></model-viewer></div>
    <script type="module" src="@/assets/model-viewer.min.js"></script>
    <p>برای چرخاندن مدل آن را بکشید. برای بزرگ‌نمایی از اسکرول یا حرکت دو انگشت استفاده کنید.</p>'''
product = catalog + old_section('features') + specs + mechanics + old_section('anatomy') + old_section('gallery') + old_section('video').replace('href="#support"', 'href="@/learn/"')
product += section('کنترل بازو در مرورگر', '<p>پنل دستگاه کنترل مفصل‌ها، <bdi>HOME</bdi> و ضبط و بازپخش را ارائه می‌دهد.</p>' + link('lab/#simulator', 'تمرین با شبیه‌ساز مرورگر', 'button'), 'development')
product += section('مدل سه‌بعدی و محدودهٔ حرکت', viewer)
product += section('کاربرد، بسته‌بندی و بدنه', cards([
    ('تمرین رباتیک', 'کنترل مفصل‌ها، ساخت توالی حرکت و تمرین برداشتن و قراردادن اجسام سبک در چارچوب دستورالعمل دستگاه.'),
    ('اجزای کیت در دفترچهٔ موجود', 'قطعات بدنه، سرووها، پیچ و اتصالات، پیچ‌گوشتی و آچار آلن. فهرست نهایی اقلام همراه را هنگام سفارش بررسی کنید.'),
    ('بدنهٔ چاپ سه‌بعدی', 'رد لایه‌های چاپ ممکن است روی بدنه دیده شود. هنگام باز و بسته کردن قطعات، پیچ‌ها را بیش از حد سفت نکنید.'),
]), 'applications')
product += section('خرید کیت بازوی رباتیک ESP32 و کاربردهای آموزشی', '<p>اگر به دنبال <strong>خرید کیت بازوی رباتیک ESP32</strong> برای یادگیری کنترل سروو، برنامه‌نویسی میکروکنترلر و آشنایی با ساختار یک بازوی واقعی هستید، RP-01 یک پلتفرم آموزشی با کنترلر ESP32 و درایور PCA9685 است. کنترل محلی از طریق Wi-Fi و رابط تحت وب انجام می‌شود.</p><p>این محصول یک <strong>بازوی رباتیک ۵ درجه آزادی آموزشی</strong> به‌همراه گیره است؛ پنج محور برای حرکت بازو و یک محرک برای باز و بسته کردن گیره در نظر گرفته شده است. امکان کنترل جداگانه مفصل‌ها و ضبط و بازپخش توالی حرکت، تمرین پروژه‌های رباتیک را ساده‌تر می‌کند.</p><p>در پروژه‌هایی با موضوع <strong>کنترل بازوی رباتیک با وای‌فای و وب‌سرور</strong> می‌توان معماری ارتباط محلی دستگاه، دریافت فرمان در ESP32 و تولید سیگنال PWM با PCA9685 را بررسی کرد. برای استفاده از آن به‌عنوان <strong>کیت رباتیک مناسب پروژه دانشجویی</strong> نیز می‌توان موضوعاتی مانند کالیبراسیون سروو، سینماتیک، برنامه‌ریزی مسیر و شبیه‌سازی را توسعه داد.</p><p>مطالعه بیشتر: <a href="@/journal/esp32-robotic-arm-kit/">کیت بازوی رباتیک ESP32</a> · <a href="@/journal/five-dof-educational-robotic-arm/">بازوی رباتیک پنج درجه آزادی</a> · <a href="@/journal/wifi-webserver-robotic-arm-control/">کنترل با Wi-Fi و وب‌سرور</a> · <a href="@/journal/robotic-kit-student-project/">کیت رباتیک برای پروژه دانشجویی</a>.</p><p>توجه: قابلیت شبیه‌سازی در MATLAB، Simulink یا RoboDK با اتصال مستقیم نرم‌افزار به سخت‌افزار یکسان نیست؛ اتصال واقعی به رابط و پروتکل سازگار نیاز دارد. <a href="@/journal/">راهنماهای فنی و پروژه‌ها را در مجله بخوانید.</a></p><a class="button primary" href="https://www.digikala.com/product/dkp-23511540/" target="_blank" rel="noopener noreferrer">خرید RP-01 از دیجی‌کالا</a>', 'buying-guide')
product += old_section('support').replace('href="@/assets/rp-01-guide.txt" download', 'href="@/downloads/"').replace('دانلود راهنمای شروع ↓', 'مرکز دانلود ←')
page('products/rp-01/', 'خرید بازوی رباتیک آموزشی RP-01 | کیت ESP32 پنج محور', 'خرید بازوی رباتیک آموزشی RP-01 روبوپارسا؛ کیت ESP32 و PCA9685 با پنج محور حرکتی، کنترل تحت وب و Wi-Fi، ضبط و بازپخش حرکت برای آموزش و پروژه دانشجویی.', product, schema='Product')

learning = [
    ('راه‌اندازی اولیه و HOME', 'بازو را ایستاده روی سطح ثابت بگذارید و فضای حرکت را خالی کنید. پس از اتصال به پنل کنترل، HOME را بزنید و تا پایان حرکت صبر کنید.'),
    ('اتصال به Wi-Fi دستگاه', 'در تنظیمات شبکه، شبکهٔ مشخص‌شده برای نسخهٔ دستگاه را انتخاب کنید. سپس آدرس پنل را طبق برچسب یا راهنمای همان نسخه در مرورگر باز کنید.'),
    ('کنترل دستی', 'پس از HOME، با تغییر کوچک زاویهٔ یک مفصل شروع کنید. جهت حرکت را بررسی کنید و سپس مفصل بعدی را امتحان کنید.'),
    ('ضبط و اجرای حرکت', 'ضبط را شروع کنید، موقعیت‌ها را به ترتیب ثبت کنید و ضبط را پایان دهید. پیش از بازپخش، مسیر بازو را خالی کنید.'),
    ('مونتاژ و دمونتاژ', 'برق را قطع کنید. جهت قطعات و مسیر سیم‌ها را پیش از جداکردن ثبت کنید. هنگام مونتاژ، جهت قطعات و مسیر عبور سیم‌ها را بررسی کنید و پیچ‌های بدنهٔ چاپی را بیش از حد سفت نکنید.'),
    ('نگهداری و عیب‌یابی', 'در صورت گیرکردن یا صدای غیرعادی، حرکت را متوقف و برق را قطع کنید. در حالت خاموش، مانع، لقی قطعات و اتصالات را بررسی کنید. به مفصل یا گیره فشار وارد نکنید.'),
    ('ایمنی', 'دست‌ها و کابل‌ها را از مسیر حرکت مفصل‌ها و گیره دور نگه دارید. استفادهٔ کودکان و نوجوانان با نظارت بزرگسال انجام شود.'),
]
page('learn/', 'آموزش رباتیک', 'راهنمای اتصال، راه‌اندازی، کنترل و نگهداری بازوی RP-01 و تمرین‌های یادگیری رباتیک.', section('راهنمای کار با RP-01', faq(learning)) + section('تمرین عملی در مرورگر', link('lab/#simulator', 'باز کردن شبیه‌ساز', 'button') + ' ' + link('downloads/', 'دانلود راهنمای شروع', 'button')), schema='LearningResource')

dev = cards([
    ('معماری سخت‌افزار', 'در RP-01 مسیر کنترل از رابط وب به ESP32، سپس درایور PCA9685 و سرووها می‌رسد. ' + link('products/rp-01/#parts', 'تصاویر اجزای داخلی')),
    ('کنترلر ESP32', 'لایهٔ دریافت فرمان را از محدودیت مفصل، صف حرکت و خروجی درایور جدا کنید. ابتدا منطق را بدون اتصال به سخت‌افزار آزمایش کنید.'),
    ('درایور PCA9685 و سرووها', 'کنترلر مقادیر خروجی PWM را از طریق I²C به درایور می‌فرستد. عرض پالس، جهت و نقطهٔ صفر هر سروو باید برای همان قطعه و اتصال کالیبره شوند.'),
    ('شبکه و API', 'وجود رابط تحت وب در دستگاه مشخص است. مشخصات عمومی API و نمونهٔ فراخوانی اختصاصی برای انتشار در دسترس نیست.'),
    ('فایل‌های شبیه‌سازی', link('lab/#simulator', 'شبیه‌ساز مرورگر') + ' در دسترس است. فایل‌های مهندسی پس از تأیید مدل و مقیاس به ' + link('downloads/', 'مرکز دانلود') + ' اضافه می‌شوند.'),
    ('تاریخچهٔ نرم‌افزار دستگاه', 'تاریخچهٔ تأییدشدهٔ میان‌افزار در دسترس نیست. <a href="https://github.com/aminparsafar/roboparsa-website/commits/main/">تاریخچهٔ تغییرات وب‌سایت</a> را در GitHub ببینید.'),
])
page('developers/', 'مرکز توسعه‌دهندگان', 'معماری کنترل، اصول کار ESP32 و PCA9685 و تمرین‌های برنامه‌نویسی و شبیه‌سازی برای دانشجویان و توسعه‌دهندگان.', section('مستندات فنی', dev) + section('نمونه‌کد آموزشی', '''<p>این نمونهٔ مستقل پایتون مسیر مفصل فرضی را روی رایانه محاسبه و چاپ می‌کند. اعداد ورودی صرفاً برای تمرین هستند.</p>
<pre dir="ltr"><code>def interpolate(start, end, samples):
    if samples &lt; 2:
        raise ValueError("At least two samples required")
    return [start + (end - start) * i / (samples - 1)
            for i in range(samples)]

for position in interpolate(10, 40, 7):
    print(round(position, 1))</code></pre>
<p>در مرحلهٔ بعد، محدودیت‌ها و واحدهای مدل را در شبیه‌ساز بررسی کنید. برای توسعهٔ سخت‌افزار، ابتدا قطعهٔ جدید را جدا از دستگاه بررسی کنید و سپس سازگاری مکانیکی و الکتریکی را بسنجید.</p>'''))

projects = [
    ('کنترل با Python', 'تبدیل موقعیت‌های ورودی به توالی فرمان در یک برنامهٔ رومیزی', 'آزمون و تکرار حرکت', 'متوسط', 'پایتون و قرارداد فرمان تأییدشده برای اتصال به دستگاه', 'رایانه، شبیه‌ساز یا دستگاه و رابط تأییدشده'),
    ('ESP32 و Arduino C++', 'پیاده‌سازی صف حرکت و کنترل تدریجی خروجی', 'تمرین برنامه‌نویسی نهفته', 'متوسط', 'C++ و مبانی I²C و PWM', 'برد توسعه ESP32، درایور و ابزار آزمایش'),
    ('سینماتیک مستقیم و معکوس', 'محاسبه موقعیت گیره از زوایا و حل زوایای متناظر برای هدف', 'رسیدن به نقطهٔ مشخص', 'پیشرفته', 'جبر خطی، زنجیرهٔ مفصل‌ها و ابعاد اندازه‌گیری‌شده', 'رایانه و مدل هندسی'),
    ('برنامه‌ریزی مسیر', 'درون‌یابی بین نقاط و بررسی برخورد و محدودیت مفصل', 'حرکت نرم بین دو موقعیت', 'پیشرفته', 'سینماتیک و مدل موانع', 'رایانه و شبیه‌ساز'),
    ('MATLAB و Simulink', 'مدل‌کردن زنجیره حرکت و مقایسه پاسخ به ورودی‌ها', 'بررسی الگوریتم کنترل', 'پیشرفته', 'مدل هندسی و مبانی کنترل', 'رایانه و نرم‌افزار و بسته‌های موردنیاز'),
    ('ROS', 'انتشار حالت مفصل‌ها و برنامه‌ریزی حرکت با مدل روباتی', 'ساخت پشتهٔ رباتیک قابل توسعه', 'پیشرفته', 'Linux، ROS و مدل URDF معتبر', 'رایانه و محیط شبیه‌سازی ROS'),
    ('بینایی ماشین و OpenCV', 'یافتن موقعیت جسم از تصویر دوربین و تبدیل آن به مختصات میز', 'برداشت جسم با راهنمایی تصویر', 'پیشرفته', 'Python، کالیبراسیون و تبدیل مختصات', 'دوربین، نور ثابت و رایانه'),
    ('تشخیص رنگ و تفکیک اجسام', 'آستانه‌گذاری رنگ در فضای HSV و ارسال جسم به سبد متناظر', 'تمرین دسته‌بندی اجسام', 'متوسط', 'پردازش تصویر و تعریف موقعیت سبدها', 'دوربین، اجسام رنگی و سبد نمونه'),
    ('کنترل با جوی‌استیک', 'تبدیل ورودی محورها به سرعت یا تغییر موقعیت مفصل', 'هدایت دستی و تمرین هماهنگی', 'متوسط', 'خواندن ورودی و تعریف ناحیهٔ مرده و توقف', 'جوی‌استیک و رایانه یا برد توسعه'),
    ('اینترنت اشیا (IoT)', 'ثبت وضعیت فرمان و نمایش آن در داشبورد روی شبکهٔ محلی', 'پایش وضعیت جلسه‌های تمرین', 'متوسط', 'شبکه، قالب پیام و مدیریت دسترسی', 'شبکهٔ محلی و رایانه یا برد توسعه'),
    ('طراحی گریپر', 'طراحی فک برای شکل جسم و آزمون اولیه در مدل', 'گرفتن اجسام با هندسه‌های متفاوت', 'متوسط', 'CAD، اندازه‌گیری رابط اتصال و شناخت محدودیت محرک', 'کولیس، ابزار CAD و چاپگر سه‌بعدی'),
    ('شبیه‌سازی اتوماسیون صنعتی', 'تعریف ایستگاه برداشت، بازرسی و تحویل با چرخه کاری قابل تکرار', 'آموزش منطق خط تولید رومیزی', 'پیشرفته', 'کنترل ترتیبی و تعریف سیگنال وضعیت', 'شبیه‌ساز، رایانه و در صورت اجرا حسگرهای خارجی'),
    ('دوقلوی دیجیتال', 'همگام‌کردن مدل دیجیتال با فرمان‌های ثبت‌شده و در صورت افزودن حسگر، با دادهٔ اندازه‌گیری', 'مقایسه فرمان و رفتار مشاهده‌شده', 'پیشرفته', 'مدل هندسی، زمان‌بندی پیام‌ها و مسیر داده', 'رایانه، مدل معتبر و برای بازخورد واقعی حسگر خارجی'),
]
lab_cards = '<div class="cards development-cards">' + ''.join(
    f'<article><div><h3>{title}</h3><p>{desc}.</p><dl class="project-spec"><dt>کاربرد</dt><dd>{use}</dd><dt>سطح</dt><dd>{level}</dd><dt>پیش‌نیاز</dt><dd>{prereq}</dd><dt>تجهیزات</dt><dd>{tools}</dd></dl></div></article>'
    for title, desc, use, level, prereq, tools in projects
) + '</div>'
sim = '''<p id="sim-help">شبیه‌ساز آموزشی مرورگر. هیچ فرمانی به دستگاه ارسال نمی‌شود. دامنه‌ها و هندسهٔ نمایش‌داده‌شده فرضی هستند.</p>
<noscript><p>برای اجرای شبیه‌ساز JavaScript را فعال کنید.</p></noscript>
<div class="sim-panel" data-simulator aria-describedby="sim-help" hidden>
  <div class="sim-display">
    <canvas width="640" height="480" aria-label="نمای شماتیک مفصل‌های بازو"></canvas>
    <p data-joint-description></p>
  </div>
  <div class="sim-controls">
    <div data-joints></div>
    <div class="actions"><button type="button" data-home>HOME</button><button type="button" data-record>شروع ضبط</button>
    <button type="button" data-add disabled>ثبت وضعیت</button><button type="button" data-play disabled>بازپخش</button>
    <button type="button" data-stop disabled>توقف</button></div>
    <p role="status" data-sim-status>آمادهٔ تمرین</p>
  </div>
</div><script src="@/assets/simulator.js" defer></script>'''
page('lab/', 'آزمایشگاه رباتیک', 'حرکت مفصل‌ها را در مرورگر تمرین کنید و پروژه‌های قابل توسعه با پایتون، ROS، بینایی ماشین و ابزارهای مهندسی را بررسی کنید.', section('شبیه‌ساز کنترل مفصل‌ها', sim, 'simulator') + section('پروژه‌های قابل توسعه', '<p>هر پروژه به پیاده‌سازی نرم‌افزاری و در صورت نیاز به ابزار یا قطعات تکمیلی نیاز دارد.</p>' + lab_cards), schema='CollectionPage')

page('downloads/', 'مرکز دانلود', 'فایل‌های عمومی ROBO PARSA را بر اساس راهنمای کاربر، مستندات توسعه و رسانه پیدا کنید.', section('راهنمای کاربر', '<div class="actions"><a class="button primary" href="@/manual/">دفترچه جامع آنلاین RP-01</a><a class="button primary" href="@/assets/rp-01-quick-start.pdf" download>راهنمای شروع RP-01 · PDF</a><a class="button" href="@/assets/rp-01-guide.txt" download>راهنمای شروع · TXT</a></div>') + section('منابع توسعه و رسانه', cards([
    ('مستندات و نمونه‌ها', link('developers/', 'مستندات فنی و نمونه‌کد آموزشی')),
    ('مدل مهندسی', 'فایل سه‌بعدی و فایل‌های شبیه‌سازی تأییدشده در دسترس نیستند.'),
    ('مرور تصویری', '<a href="@/assets/rp-01-overview.mp4" download>دانلود مرور تصویری محصول · MP4</a>'),
])), schema='CollectionPage')

articles = [
    ('درجات آزادی بازو را چطور بشماریم؟', 'هر حرکت مستقل مفصل یک درجهٔ آزادی به زنجیرهٔ حرکت می‌دهد. باز و بسته شدن گیره را جداگانه ثبت کنید تا مشخص شود کدام فرمان وضعیت بازو و کدام فرمان نحوهٔ گرفتن جسم را تغییر می‌دهد. در شبیه‌ساز، ابتدا پایه را تغییر دهید و سپس همان کار را با مچ انجام دهید و جهت گیره را مقایسه کنید.'),
    ('توالی حرکت را با چند نقطه طراحی کنید', 'برای تمرین برداشت و تحویل، موقعیت بالای جسم، نزدیک‌شدن، گرفتن، بلندکردن و رهاکردن را جداگانه در نظر بگیرید. ابتدا فاصله و جهت هر وضعیت را در شبیه‌ساز بررسی کنید. اگر مسیر بین دو وضعیت از مانع عبور می‌کند، یک نقطهٔ میانی اضافه کنید.'),
    ('از تصویر دوربین تا مختصات میز', 'برای آزمایش تفکیک رنگ، نور را ثابت نگه دارید و مرکز جسم را در تصویر پیدا کنید. اگر همهٔ اجسام روی یک صفحه هستند، با چند نقطهٔ مرجع می‌توان نگاشت تصویر به همان صفحه را تخمین زد. پس از کالیبراسیون، نتیجه را با چند نقطهٔ مستقل بررسی کنید.'),
]
page('journal/', 'مجله رباتیک', 'آموزش عملی رباتیک، کنترل ESP32 و PCA9685، شبیه‌سازی بازوی رباتیک در MATLAB و RoboDK و پروژه‌های مهندسی.', section('راهنماهای انتخاب و کاربرد بازوی رباتیک', '<div class="cards"><article><div><h3>' + link('journal/esp32-robotic-arm-kit/', 'خرید کیت بازوی رباتیک ESP32') + '</h3><p>معرفی پلتفرم RP-01</p></div></article><article><div><h3>' + link('journal/five-dof-educational-robotic-arm/', 'بازوی رباتیک ۵ درجه آزادی آموزشی') + '</h3><p>پنج محور حرکتی و گیره</p></div></article><article><div><h3>' + link('journal/wifi-webserver-robotic-arm-control/', 'کنترل بازوی رباتیک با وای‌فای و وب‌سرور') + '</h3><p>ارتباط محلی ESP32</p></div></article><article><div><h3>' + link('journal/robotic-kit-student-project/', 'کیت رباتیک مناسب پروژه دانشجویی') + '</h3><p>ایده‌های پروژه</p></div></article></div>') + section('راهنماهای تخصصی MATLAB، RoboDK و برنامه‌نویسی', '<div class="cards"><article><div><h3>' + link('journal/esp32-pca9685-servo-control/', 'کنترل سروو با ESP32 و PCA9685') + '</h3><p>معماری PWM و I²C</p></div></article><article><div><h3>' + link('journal/matlab-robot-arm-simulation/', 'شبیه‌سازی بازوی رباتیک در MATLAB') + '</h3><p>سینماتیک و مسیر</p></div></article><article><div><h3>' + link('journal/robodk-robot-arm-simulation/', 'مدل‌سازی بازو در RoboDK') + '</h3><p>فریم‌ها و مسیرکاری</p></div></article><article><div><h3>' + link('journal/robot-arm-kinematics/', 'سینماتیک مستقیم و معکوس') + '</h3><p>مدل‌سازی مفصل‌ها</p></div></article><article><div><h3>' + link('journal/robotic-arm-final-project/', 'پروژه پایانی مهندسی') + '</h3><p>ایده‌های پروژه</p></div></article></div>') + section('مقاله‌های آموزشی', ''.join(f'<article class="journal-article" id="article-{n}"><h3>{title}</h3><p>{body}</p></article>' for n, (title, body) in enumerate(articles, 1)) + link('lab/#simulator', 'تمرین در آزمایشگاه', 'button')), schema='CollectionPage')

timeline = [
    ('ایده‌پردازی', 'تعریف هدف آموزشی و سناریوهای استفاده'), ('طراحی اولیه', 'انتخاب چیدمان مفصل‌ها و فرم کلی بازو'),
    ('مدل‌سازی سه‌بعدی', 'ساخت مدل و بررسی تداخل قطعات'), ('طراحی مکانیکی', 'طراحی اتصال‌ها، مسیر سیم و گیره'),
    ('انتخاب قطعات الکترونیکی', 'انتخاب کنترلر، درایور و محرک‌ها'), ('چاپ سه‌بعدی', 'ساخت قطعات بدنه و بررسی انطباق'),
    ('مونتاژ', 'نصب بردها، موتور‌ها و قطعات بدنه'), ('برنامه‌نویسی', 'پیاده‌سازی کنترل مفصل‌ها و توالی حرکت'),
    ('آزمایش و بهینه‌سازی', 'بررسی حرکت، تداخل اجزا و تجربهٔ کنترل'), ('توسعه محصول', 'بازبینی طراحی بر پایهٔ مشاهده و آزمون'),
]
page('about/', 'درباره ROBO PARSA', 'ROBO PARSA روی طراحی و مهندسی ابزار رباتیک آموزشی و توسعه‌پذیر تمرکز دارد.', section('از ایده تا ساخت', '<ol class="timeline">' + ''.join(f'<li><h3>{title}</h3><p>{desc}</p></li>' for title, desc in timeline) + '</ol>'), schema='AboutPage')

page('support/', 'پشتیبانی و ارتباط با ما', 'راهنمای رفع خطاهای رایج RP-01 و مسیر گزارش مشکل وب‌سایت ROBO PARSA.', section('پرسش‌ها و مشکلات رایج', faq([learning[0], learning[1], learning[5]])) + section('راه‌های ارتباط', '<p>برای مشکل وب‌سایت، صفحه و مراحل بازتولید آن را در مخزن عمومی گزارش کنید.</p><a class="button" href="https://github.com/aminparsafar/roboparsa-website/issues">گزارش مشکل وب‌سایت در GitHub</a><p>راه تماس مستقیم پشتیبانی دستگاه در انتظار اطلاعات رسمی برند است.</p>'), schema='ContactPage')

page('404.html', 'صفحه پیدا نشد', 'نشانی صفحه تغییر کرده یا در دسترس نیست.', '<div class="actions">' + link('', 'رفتن به صفحه اصلی', 'button') + link('products/rp-01/', 'مشاهده RP-01', 'button') + '</div>')
(root / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{base}{route}</loc></url>\n' for route in routes) + ''.join(f'  <url><loc>{base}journal/{slug}/</loc></url>\n' for slug in ['esp32-pca9685-servo-control','matlab-robot-arm-simulation','robodk-robot-arm-simulation','robot-arm-kinematics','robotic-arm-final-project']) + f'  <url><loc>{base}manual/</loc></url>\n' + '</urlset>\n')
(root / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n')
