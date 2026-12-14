/**
 * Page copy in Russian, English and Turkish. Static text carries data-i18n (text),
 * data-i18n-html (text with inline markup from this file only) or data-i18n-attr
 * ("attr:key; attr:key"). Scripts read the rest with t(). The entry gate and the
 * header switch share one language; it starts from the browser language.
 */
const COPY = {
  ru: {
    'doc.title': 'Creator Team — Сниппет для Telegram',
    'nav.mock': 'Макет',
    'nav.how': 'Внедрение',
    'nav.files': 'Файлы',
    zip: 'Скачать ZIP',
    eyebrow: '<i></i> Макет <span> / </span> До внедрения',
    title: 'Сниппет для<br><em>Telegram</em>',
    lead: 'Как будет выглядеть Creator Team, когда вы поделитесь сайтом в чате.',
    'share.how': 'Способ отправки',
    'opt.link': 'Ссылка на сайт',
    'opt.link.sub': 'Карточка с обложкой',
    'opt.video': 'Пост с анимацией',
    'opt.video.sub': 'Видео со ссылкой в подписи',
    'action.copy': 'Скопировать ссылку',
    'action.mp4': 'Скачать MP4',
    howto: 'Как использовать',
    compare: 'Сравнение с исходным скриншотом',
    before: 'До',
    after: 'После',
    'theme.light': 'Светлая тема чата',
    'theme.dark': 'Тёмная тема чата',
    chats: 'Чаты',
    saved: 'Избранное',
    today: 'Сегодня',
    'card.open': 'Открыть сайт Creator Team в новой вкладке',
    'cover.alt': 'Глеб и Суде за рабочим столом',
    'old.alt': 'Обложка из скриншота с двумя комнатами и таймером',
    'video.play': 'Воспроизвести видео',
    'video.pause': 'Приостановить видео',
    message: 'Сообщение',
    'explain.link': 'При отправке URL Telegram сам выбирает превью. Рассчитывайте на картинку без автозапуска.',
    'explain.old': 'Прежняя обложка с таймером и двумя комнатами. Нажмите «После», чтобы увидеть новый вариант.',
    'explain.video':
      'Ролик можно запустить в чате. Автозапуск зависит от настроек зрителя. На сайт ведёт ссылка под видео.',
    'how.title': 'Как использовать',
    'open.site': 'Открыть сайт',
    'site.kicker': 'Для сайта',
    'site.title': 'Настроить превью ссылки',
    'site.1':
      'Загрузите PNG и MP4 в <code>/assets/</code> на <strong>girisimciler.zgo.design</strong>. Проверьте, что оба файла открываются по HTTPS.',
    'site.2':
      'Замените теги Open Graph и Twitter в <code>&lt;head&gt;</code> страницы <code>/en/</code>. Если сборщик изменил имена файлов, обновите адреса в коде.',
    'site.3':
      'Вставьте URL в «Избранное» в Telegram. Если доступен выбор размера, выберите крупную картинку. Проверьте, что видна новая обложка целиком.',
    showcode: 'Посмотреть метатеги',
    'post.kicker': 'Для публикации',
    'post.title': 'Отправить анимацию',
    'post.1':
      'Скачайте MP4 и прикрепите его к сообщению как видео. Ролик длится шесть секунд и идёт без звука. Для такого поста достаточно видео и ссылки.',
    'post.2': 'Вставьте подпись со ссылкой на сайт. Если Telegram добавил отдельное превью ссылки, его можно убрать.',
    'post.3':
      'Отправьте тест в «Избранное». Проверьте, что ролик можно посмотреть, а ссылка в подписи открывает английскую страницу.',
    'copy.caption': 'Скопировать подпись',
    'faq.anim': 'Почему анимация доступна не у всех?',
    'faq.anim.body':
      'Для обычной ссылки Telegram сам выбирает медиа. Тег <code>og:video</code> указывает на ролик, но не гарантирует его показ. Поэтому в макете ссылки показана статичная обложка. В посте с вложением видео доступно отдельно. Автозапуск зависит от настроек получателя, а интерфейс чата может отличаться от макета.',
    'faq.link.previews': 'Превью ссылок в Telegram',
    'faq.link.types': 'Типы карточек',
    'faq.old': 'Что делать, если видна старая картинка?',
    'faq.old.body':
      'Проверьте адрес <code>og:image</code> в исходном HTML и удалите дублирующие теги. Для проверки отправьте в «Избранное» ссылку с новым параметром <code>?preview=ct2</code>. Telegram может временно сохранять предыдущую карточку в кеше.',
    'qa.title': 'Проверка перед запуском',
    'qa.progress': '{n} из 4',
    'qa.1': 'Обложка и ролик открываются по адресам из метатегов.',
    'qa.2': 'В новой карточке видно обоих героев и название без чёрных полей.',
    'qa.3': 'Видео в тестовом посте проигрывается до конца без звука.',
    'qa.4': 'Карточка и ссылка в подписи открывают страницу <code>/en/</code>.',
    'qa.note': 'Отмечайте пункты после проверки в Telegram. Отметки действуют, пока открыта страница.',
    'files.title': 'Материалы',
    'files.all': 'Готовые файлы · 1,8 МБ',
    'file.png': 'Обложка PNG',
    'file.png.meta': '1200 × 630 · 253 КБ',
    'file.mp4': 'Видео MP4',
    'file.mp4.meta': '6 с · 30 к/с · 589 КБ',
    'file.gif': 'Анимация GIF',
    'file.gif.meta': '720 × 378 · 984 КБ',
    'file.meta': 'Метатеги HTML',
    'file.meta.meta': 'Для /en/ · 2 КБ',
    'foot.title': 'Creator Team · Макет для Telegram',
    'foot.back': 'К макету',
    'modal.title': 'Метатеги для /en/',
    close: 'Закрыть',
    'copy.code': 'Скопировать код',
    'toast.link': 'Ссылка скопирована',
    'toast.caption': 'Подпись со ссылкой скопирована',
    'toast.code': 'Код скопирован',
    'toast.nomp4': 'Загрузите MP4 для просмотра в плеере',
    'copy.prompt': 'Скопируйте текст',
    'cta.hey': 'Псс!',
    'cta.text': 'Загляни в наш CEO-дашборд →',
    'cta.label': 'Открыть CEO-дашборд Creator Team',
    'cta.close': 'Скрыть',
  },
  en: {
    'doc.title': 'Creator Team — Telegram link preview',
    'nav.mock': 'Mock-up',
    'nav.how': 'Setup',
    'nav.files': 'Files',
    zip: 'Download ZIP',
    eyebrow: '<i></i> Mock-up <span> / </span> Before rollout',
    title: 'Link preview for<br><em>Telegram</em>',
    lead: 'How Creator Team will look when you share the site in a chat.',
    'share.how': 'How to share',
    'opt.link': 'Link to the site',
    'opt.link.sub': 'A card with a cover',
    'opt.video': 'Post with animation',
    'opt.video.sub': 'A video with the link in the caption',
    'action.copy': 'Copy link',
    'action.mp4': 'Download MP4',
    howto: 'How to use',
    compare: 'Compare with the original screenshot',
    before: 'Before',
    after: 'After',
    'theme.light': 'Light chat theme',
    'theme.dark': 'Dark chat theme',
    chats: 'Chats',
    saved: 'Saved Messages',
    today: 'Today',
    'card.open': 'Open the Creator Team site in a new tab',
    'cover.alt': 'Gleb and Sude at their desk',
    'old.alt': 'The old cover with two rooms and a timer',
    'video.play': 'Play video',
    'video.pause': 'Pause video',
    message: 'Message',
    'explain.link': 'When you send a URL, Telegram picks the preview itself. Expect a still image without autoplay.',
    'explain.old': 'The previous cover with the timer and two rooms. Tap “After” to see the new one.',
    'explain.video':
      'The clip plays right in the chat. Autoplay depends on the viewer’s settings. The link under the video leads to the site.',
    'how.title': 'How to use',
    'open.site': 'Open the site',
    'site.kicker': 'For the site',
    'site.title': 'Set up the link preview',
    'site.1':
      'Upload the PNG and MP4 to <code>/assets/</code> on <strong>girisimciler.zgo.design</strong>. Check that both files open over HTTPS.',
    'site.2':
      'Replace the Open Graph and Twitter tags in the <code>&lt;head&gt;</code> of the <code>/en/</code> page. If the build renamed the files, update the URLs in the code.',
    'site.3':
      'Paste the URL into Saved Messages in Telegram. If you can pick a size, choose the large image. Check that the new cover shows in full.',
    showcode: 'Show the meta tags',
    'post.kicker': 'For a post',
    'post.title': 'Send the animation',
    'post.1':
      'Download the MP4 and attach it to a message as a video. The clip is six seconds long and silent. A video and a link are all this post needs.',
    'post.2':
      'Paste the caption with the link to the site. If Telegram adds a separate link preview, you can remove it.',
    'post.3':
      'Send a test to Saved Messages. Check that the clip plays and the link in the caption opens the English page.',
    'copy.caption': 'Copy the caption',
    'faq.anim': 'Why doesn’t everyone see the animation?',
    'faq.anim.body':
      'For a plain link Telegram picks the media itself. The <code>og:video</code> tag points to the clip but does not guarantee it is shown, so the link mock-up shows a still cover. In a post with an attachment the video is available on its own. Autoplay depends on the recipient’s settings, and the chat interface may differ from the mock-up.',
    'faq.link.previews': 'Link previews in Telegram',
    'faq.link.types': 'Card types',
    'faq.old': 'What if the old image still shows?',
    'faq.old.body':
      'Check the <code>og:image</code> URL in the page source and remove duplicate tags. To test, send the link with a new parameter, <code>?preview=ct2</code>, to Saved Messages. Telegram may keep the previous card in its cache for a while.',
    'qa.title': 'Pre-launch check',
    'qa.progress': '{n} of 4',
    'qa.1': 'The cover and the clip open at the URLs in the meta tags.',
    'qa.2': 'The new card shows both characters and the title, with no black bars.',
    'qa.3': 'The video in the test post plays to the end, silently.',
    'qa.4': 'The card and the link in the caption open the <code>/en/</code> page.',
    'qa.note': 'Tick each item after checking it in Telegram. The ticks last while the page is open.',
    'files.title': 'Materials',
    'files.all': 'Ready files · 1.8 MB',
    'file.png': 'PNG cover',
    'file.png.meta': '1200 × 630 · 253 KB',
    'file.mp4': 'MP4 video',
    'file.mp4.meta': '6 s · 30 fps · 589 KB',
    'file.gif': 'GIF animation',
    'file.gif.meta': '720 × 378 · 984 KB',
    'file.meta': 'HTML meta tags',
    'file.meta.meta': 'For /en/ · 2 KB',
    'foot.title': 'Creator Team · Telegram mock-up',
    'foot.back': 'Back to the mock-up',
    'modal.title': 'Meta tags for /en/',
    close: 'Close',
    'copy.code': 'Copy the code',
    'toast.link': 'Link copied',
    'toast.caption': 'Caption with the link copied',
    'toast.code': 'Code copied',
    'toast.nomp4': 'Download the MP4 to watch it in a player',
    'copy.prompt': 'Copy the text',
    'cta.hey': 'Psst!',
    'cta.text': 'Peek into our CEO dashboard →',
    'cta.label': 'Open the Creator Team CEO dashboard',
    'cta.close': 'Hide',
  },
  tr: {
    'doc.title': 'Creator Team — Telegram bağlantı önizlemesi',
    'nav.mock': 'Maket',
    'nav.how': 'Kurulum',
    'nav.files': 'Dosyalar',
    zip: 'ZIP indir',
    eyebrow: '<i></i> Maket <span> / </span> Yayından önce',
    title: '<em>Telegram</em> için<br>önizleme',
    lead: 'Siteyi bir sohbette paylaştığında Creator Team böyle görünecek.',
    'share.how': 'Paylaşım şekli',
    'opt.link': 'Site bağlantısı',
    'opt.link.sub': 'Kapak görselli kart',
    'opt.video': 'Animasyonlu gönderi',
    'opt.video.sub': 'Açıklamasında bağlantı olan video',
    'action.copy': 'Bağlantıyı kopyala',
    'action.mp4': 'MP4 indir',
    howto: 'Nasıl kullanılır',
    compare: 'Orijinal ekran görüntüsüyle karşılaştır',
    before: 'Önce',
    after: 'Sonra',
    'theme.light': 'Açık sohbet teması',
    'theme.dark': 'Koyu sohbet teması',
    chats: 'Sohbetler',
    saved: 'Kayıtlı Mesajlar',
    today: 'Bugün',
    'card.open': 'Creator Team sitesini yeni sekmede aç',
    'cover.alt': 'Gleb ve Sude çalışma masasında',
    'old.alt': 'İki oda ve sayaçlı eski kapak',
    'video.play': 'Videoyu oynat',
    'video.pause': 'Videoyu duraklat',
    message: 'Mesaj',
    'explain.link':
      'Bir URL gönderdiğinde önizlemeyi Telegram kendisi seçer. Otomatik oynatma olmadan bir görsel bekle.',
    'explain.old': 'Sayaçlı ve iki odalı eski kapak. Yenisini görmek için “Sonra”ya dokun.',
    'explain.video':
      'Video sohbetin içinde oynatılabilir. Otomatik oynatma izleyicinin ayarlarına bağlı. Siteye videonun altındaki bağlantı götürür.',
    'how.title': 'Nasıl kullanılır',
    'open.site': 'Siteyi aç',
    'site.kicker': 'Site için',
    'site.title': 'Bağlantı önizlemesini ayarla',
    'site.1':
      'PNG ve MP4 dosyalarını <strong>girisimciler.zgo.design</strong> üzerinde <code>/assets/</code> klasörüne yükle. İkisinin de HTTPS ile açıldığını kontrol et.',
    'site.2':
      '<code>/en/</code> sayfasının <code>&lt;head&gt;</code> bölümündeki Open Graph ve Twitter etiketlerini değiştir. Derleme dosya adlarını değiştirdiyse koddaki adresleri güncelle.',
    'site.3':
      'URL’yi Telegram’da Kayıtlı Mesajlar’a yapıştır. Boyut seçebiliyorsan büyük görseli seç. Yeni kapağın tamamen göründüğünü kontrol et.',
    showcode: 'Meta etiketlerini göster',
    'post.kicker': 'Gönderi için',
    'post.title': 'Animasyonu gönder',
    'post.1':
      'MP4’ü indir ve mesaja video olarak ekle. Video altı saniye sürüyor ve sessiz. Bu gönderi için bir video ve bir bağlantı yeterli.',
    'post.2':
      'Site bağlantısını içeren açıklamayı yapıştır. Telegram ayrıca bir bağlantı önizlemesi eklerse onu kaldırabilirsin.',
    'post.3':
      'Kayıtlı Mesajlar’a bir deneme gönder. Videonun oynadığını ve açıklamadaki bağlantının İngilizce sayfayı açtığını kontrol et.',
    'copy.caption': 'Açıklamayı kopyala',
    'faq.anim': 'Animasyonu neden herkes görmüyor?',
    'faq.anim.body':
      'Düz bir bağlantıda medyayı Telegram kendisi seçer. <code>og:video</code> etiketi videoyu gösterir ama gösterileceğini garanti etmez; bu yüzden bağlantı maketinde sabit bir kapak var. Ek olarak gönderilen videoda video ayrıca izlenebilir. Otomatik oynatma alıcının ayarlarına bağlı, sohbet arayüzü de maketten farklı olabilir.',
    'faq.link.previews': 'Telegram’da bağlantı önizlemeleri',
    'faq.link.types': 'Kart türleri',
    'faq.old': 'Eski görsel görünüyorsa ne yapmalı?',
    'faq.old.body':
      'Sayfa kaynağındaki <code>og:image</code> adresini kontrol et ve tekrarlanan etiketleri sil. Denemek için bağlantıyı yeni bir parametreyle, <code>?preview=ct2</code>, Kayıtlı Mesajlar’a gönder. Telegram önceki kartı bir süre önbellekte tutabilir.',
    'qa.title': 'Yayın öncesi kontrol',
    'qa.progress': '{n} / 4',
    'qa.1': 'Kapak ve video, meta etiketlerindeki adreslerde açılıyor.',
    'qa.2': 'Yeni kartta iki karakter ve başlık siyah boşluk olmadan görünüyor.',
    'qa.3': 'Deneme gönderisindeki video sessiz ve sonuna kadar oynuyor.',
    'qa.4': 'Kart ve açıklamadaki bağlantı <code>/en/</code> sayfasını açıyor.',
    'qa.note': 'Her maddeyi Telegram’da kontrol ettikten sonra işaretle. İşaretler sayfa açık kaldıkça durur.',
    'files.title': 'Materyaller',
    'files.all': 'Hazır dosyalar · 1,8 MB',
    'file.png': 'PNG kapak',
    'file.png.meta': '1200 × 630 · 253 KB',
    'file.mp4': 'MP4 video',
    'file.mp4.meta': '6 sn · 30 fps · 589 KB',
    'file.gif': 'GIF animasyon',
    'file.gif.meta': '720 × 378 · 984 KB',
    'file.meta': 'HTML meta etiketleri',
    'file.meta.meta': '/en/ için · 2 KB',
    'foot.title': 'Creator Team · Telegram maketi',
    'foot.back': 'Makete dön',
    'modal.title': '/en/ için meta etiketleri',
    close: 'Kapat',
    'copy.code': 'Kodu kopyala',
    'toast.link': 'Bağlantı kopyalandı',
    'toast.caption': 'Bağlantılı açıklama kopyalandı',
    'toast.code': 'Kod kopyalandı',
    'toast.nomp4': 'Oynatıcıda izlemek için MP4’ü indir',
    'copy.prompt': 'Metni kopyala',
    'cta.hey': 'Pst!',
    'cta.text': 'CEO panelimize göz at →',
    'cta.label': 'Creator Team CEO panelini aç',
    'cta.close': 'Gizle',
  },
};

export const LANGS = Object.keys(COPY);
const listeners = [];
const browser = (navigator.language || 'en').toLowerCase().split('-')[0];
let lang = LANGS.includes(browser) ? browser : 'en';

export const getLang = () => lang;

/** The copy for `key` in the current language (English if a translation is missing). */
export const t = (key, vars = {}) =>
  String(COPY[lang][key] ?? COPY.en[key] ?? key).replace(/\{(\w+)\}/g, (_, v) => vars[v] ?? '');

export function onLang(fn) {
  listeners.push(fn);
}

export function setLang(next) {
  if (!LANGS.includes(next)) return;
  lang = next;
  document.documentElement.lang = lang;
  document.title = t('doc.title');
  document.querySelectorAll('[data-i18n]').forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  document.querySelectorAll('[data-i18n-html]').forEach((el) => {
    el.innerHTML = t(el.dataset.i18nHtml); // markup comes from COPY above, never from data
  });
  document.querySelectorAll('[data-i18n-attr]').forEach((el) => {
    for (const pair of el.dataset.i18nAttr.split(';')) {
      const [attr, key] = pair.split(':').map((s) => s.trim());
      if (attr && key) el.setAttribute(attr, t(key));
    }
  });
  document.querySelectorAll('[data-page-locale]').forEach((b) => {
    b.setAttribute('aria-pressed', String(b.dataset.pageLocale === lang));
  });
  listeners.forEach((fn) => fn(lang));
}
