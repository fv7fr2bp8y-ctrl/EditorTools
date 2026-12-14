"""Text of the landing pages: 4 pages (audio, subs, tts, burn) in 6 languages.

Every claim here must match what the tool really does (index.html, app.py, media.py):
3 free transcriptions and 3 voiceovers a day, Pro 100 a day for 4.99 EUR a month,
1 video with burned-in subtitles a day free, Pro 20,
3 subtitle translations a day free (bg, en, de, fr, es, pt; Gemini), Pro 100, videos up to 15 minutes, files up to 500 MB.
"""

LANGS = ["bg", "en", "de", "fr", "es", "pt"]
KEYS = ["audio", "subs", "tts", "burn", "voice"]

UI = {
    "bg": {"locale": "bg_BG", "to_tool": "Към инструмента", "how": "Как работи",
           "faq": "Често задавани въпроси", "try": "Опитай сега", "more": "Още инструменти",
           "privacy": "Поверителност", "cookies": "Бисквитки", "langs": "Други езици",
           "note": "Без регистрация. 3 пъти на ден безплатно.",
           "note_burn": "Без регистрация. 1 видео на ден безплатно."},
    "en": {"locale": "en_US", "to_tool": "Open the tool", "how": "How it works",
           "faq": "Frequently asked questions", "try": "Try it now", "more": "More tools",
           "privacy": "Privacy", "cookies": "Cookies", "langs": "Other languages",
           "note": "No sign-up. 3 times a day for free.",
           "note_burn": "No sign-up. 1 video a day for free."},
    "de": {"locale": "de_DE", "to_tool": "Zum Tool", "how": "So funktioniert es",
           "faq": "Häufige Fragen", "try": "Jetzt ausprobieren", "more": "Weitere Tools",
           "privacy": "Datenschutz", "cookies": "Cookies", "langs": "Andere Sprachen",
           "note": "Ohne Anmeldung. 3-mal am Tag kostenlos.",
           "note_burn": "Ohne Anmeldung. 1 Video pro Tag kostenlos."},
    "fr": {"locale": "fr_FR", "to_tool": "Ouvrir l’outil", "how": "Comment ça marche",
           "faq": "Questions fréquentes", "try": "Essayer maintenant", "more": "Autres outils",
           "privacy": "Confidentialité", "cookies": "Cookies", "langs": "Autres langues",
           "note": "Sans inscription. 3 fois par jour gratuitement.",
           "note_burn": "Sans inscription. 1 vidéo par jour gratuite."},
    "es": {"locale": "es_ES", "to_tool": "Abrir la herramienta", "how": "Cómo funciona",
           "faq": "Preguntas frecuentes", "try": "Pruébalo ahora", "more": "Más herramientas",
           "privacy": "Privacidad", "cookies": "Cookies", "langs": "Otros idiomas",
           "note": "Sin registro. 3 veces al día gratis.",
           "note_burn": "Sin registro. 1 vídeo al día gratis."},
    "pt": {"locale": "pt_BR", "to_tool": "Abrir a ferramenta", "how": "Como funciona",
           "faq": "Perguntas frequentes", "try": "Experimente agora", "more": "Mais ferramentas",
           "privacy": "Privacidade", "cookies": "Cookies", "langs": "Outros idiomas",
           "note": "Sem cadastro. 3 vezes por dia grátis.",
           "note_burn": "Sem cadastro. 1 vídeo por dia grátis."},
}

# Google Play block on the "burn" pages: the Video Subtitles app does exactly this task.
SUBS_APP_URL = "https://play.google.com/store/apps/details?id=online.editortools.subtitles"
APP = {
    "bg": {"title": "Има и приложение за Android",
           "text": "„Субтитри за видео“ прави същото от телефона: избираш видео, стил и сваляш готов MP4.",
           "top": "Вземи от", "name": "Google Play"},
    "en": {"title": "Also an Android app",
           "text": "“Video Subtitles” does the same from your phone: pick a video and a style, then download a ready MP4.",
           "top": "Get it on", "name": "Google Play"},
    "de": {"title": "Auch als Android-App",
           "text": "„Video Untertitel“ macht dasselbe auf dem Handy: Video und Stil wählen, fertige MP4 herunterladen.",
           "top": "Jetzt bei", "name": "Google Play"},
    "fr": {"title": "Aussi en app Android",
           "text": "« Sous-titres vidéo » fait la même chose sur ton téléphone : choisis une vidéo et un style, puis télécharge un MP4 prêt.",
           "top": "Disponible sur", "name": "Google Play"},
    "es": {"title": "También como app para Android",
           "text": "«Subtítulos vídeo» hace lo mismo desde el móvil: elige un vídeo y un estilo y descarga un MP4 listo.",
           "top": "Disponible en", "name": "Google Play"},
    "pt": {"title": "Também como app para Android",
           "text": "\u201cLegendas de vídeo\u201d faz o mesmo pelo celular: escolha um vídeo e um estilo e baixe um MP4 pronto.",
           "top": "Disponível no", "name": "Google Play"},
}

LANG_NAME = {"bg": "Български", "en": "English", "de": "Deutsch", "fr": "Français", "es": "Español", "pt": "Português"}

FREE = {
    "bg": ("Да. Всеки ден имаш 3 транскрипции и 3 озвучавания безплатно, без регистрация. "
           "Ако ти трябват повече, EditorTools Pro дава до 100 на ден за 4,99 € на месец "
           "и се спира по всяко време."),
    "en": ("Yes. You get 3 transcriptions and 3 voiceovers a day for free, with no sign-up. "
           "If you need more, EditorTools Pro gives you up to 100 a day for €4.99 a month, "
           "and you can cancel anytime."),
    "de": ("Ja. Du hast jeden Tag 3 Transkriptionen und 3 Sprachausgaben kostenlos, ohne Anmeldung. "
           "Wenn du mehr brauchst, bekommst du mit EditorTools Pro bis zu 100 pro Tag für 4,99 € "
           "im Monat, jederzeit kündbar."),
    "fr": ("Oui. Tu as 3 transcriptions et 3 voix de synthèse gratuites par jour, sans inscription. "
           "Si tu as besoin de plus, EditorTools Pro t’en donne jusqu’à 100 par jour pour 4,99 € "
           "par mois, résiliable à tout moment."),
    "es": ("Sí. Tienes 3 transcripciones y 3 locuciones gratis al día, sin registro. "
           "Si necesitas más, EditorTools Pro te da hasta 100 al día por 4,99 € al mes "
           "y puedes cancelarlo cuando quieras."),
    "pt": ("Sim. Você tem 3 transcrições e 3 locuções grátis por dia, sem cadastro. "
           "Se precisar de mais, o EditorTools Pro dá até 100 por dia por 4,99 € por mês "
           "e você pode cancelar quando quiser."),
}

FREE_BURN = {
    "bg": ("Да. Всеки ден можеш да направиш 1 видео със субтитри безплатно, без регистрация. "
           "Видеото първо се транскрибира и това е една от 3-те безплатни транскрипции за деня. "
           "С EditorTools Pro за 4,99 € на месец правиш до 20 видеа на ден."),
    "en": ("Yes. You can make 1 video with subtitles a day for free, with no sign-up. "
           "The video is transcribed first, which uses one of your 3 free transcriptions for the day. "
           "With EditorTools Pro for €4.99 a month you can make up to 20 videos a day."),
    "de": ("Ja. Du kannst jeden Tag 1 Video mit Untertiteln kostenlos erstellen, ohne Anmeldung. "
           "Das Video wird zuerst transkribiert, das zählt als eine deiner 3 kostenlosen "
           "Transkriptionen am Tag. Mit EditorTools Pro für 4,99 € im Monat sind es bis zu 20 Videos pro Tag."),
    "fr": ("Oui. Tu peux créer 1 vidéo sous-titrée par jour gratuitement, sans inscription. "
           "La vidéo est d’abord transcrite, ce qui compte comme une de tes 3 transcriptions "
           "gratuites du jour. Avec EditorTools Pro à 4,99 € par mois, tu peux en faire jusqu’à 20 par jour."),
    "es": ("Sí. Puedes crear 1 vídeo con subtítulos al día gratis, sin registro. "
           "Primero se transcribe el vídeo, y eso cuenta como una de tus 3 transcripciones gratis "
           "del día. Con EditorTools Pro por 4,99 € al mes puedes crear hasta 20 vídeos al día."),
    "pt": ("Sim. Você pode criar 1 vídeo com legendas por dia grátis, sem cadastro. "
           "Primeiro o vídeo é transcrito, e isso conta como uma das suas 3 transcrições grátis "
           "do dia. Com o EditorTools Pro por 4,99 € por mês você cria até 20 vídeos por dia."),
}

PAGES = {
    # ------------------------------------------------------------------ BG
    "bg": {
        "audio": {
            "slug": "audio-v-tekst",
            "nav": "Аудио в текст",
            "title": "Аудио в текст на български, безплатно онлайн | EditorTools",
            "desc": ("Превърни аудио или видео запис в текст на български. Качваш файла, "
                     "изкуственият интелект го транскрибира, а ти копираш или сваляш текста. "
                     "3 файла на ден безплатно."),
            "h1": "Аудио в текст на български",
            "lead": ("Качи запис на интервю, лекция, среща или гласово съобщение и получи текста "
                     "след минути. EditorTools разпознава българска реч и още 7 езика. Готовият "
                     "текст копираш с едно натискане или го сваляш като TXT файл."),
            "cta": "Преобразувай запис в текст",
            "steps": [
                "Качи аудио или видео файл до 500 MB: MP3, WAV, M4A, OGG, MP4, MOV и други.",
                "Избери езика на записа или остави „Автоматично“.",
                "Натисни „Транскрибирай“. Текстът се появява ред по ред, докато файлът се обработва.",
            ],
            "uses_title": "За какво го ползват",
            "uses": [
                "Интервюта и подкасти, които трябва да станат статия",
                "Лекции, уебинари и обучения",
                "Срещи, разговори и протоколи",
                "Гласови бележки и диктовки",
                "Видео за YouTube и социалните мрежи",
            ],
            "faq": [
                ("Безплатно ли е?", "FREE"),
                ("Колко точно разпознава български?",
                 "Транскрипцията работи с модела Whisper. При ясен запис без много шум текстът "
                 "е много близо до казаното. При силен фон, хора, които говорят едновременно, "
                 "или диалект ще има грешки, затова прегледай текста, преди да го използваш. "
                 "По-големият модел е по-точен, но работи по-бавно."),
                ("Какви файлове мога да кача?",
                 "Аудио и видео файлове до 500 MB: MP3, WAV, M4A, OGG, FLAC, MP4, MOV, WEBM и "
                 "други често срещани формати. От видеото се взема само звукът."),
                ("Пазите ли записите ми?",
                 "Не. Файлът се обработва на нашия сървър и се изтрива веднага след "
                 "транскрипцията. Не искаме регистрация."),
                ("Може ли транскрипция на живо от микрофона?",
                 "Да. С бутона „Запис от микрофон“ говориш и текстът се появява веднага. Този "
                 "режим използва разпознаването на реч на браузъра и работи най-добре в Chrome."),
            ],
        },
        "subs": {
            "slug": "subtitri-ot-video",
            "nav": "Субтитри от видео",
            "title": "Субтитри от видео, SRT и VTT файл онлайн безплатно | EditorTools",
            "desc": ("Направи субтитри от видео на български. Качваш видеото, получаваш текста с "
                     "времена и сваляш готов SRT или VTT файл за YouTube, Premiere Pro или DaVinci Resolve. "
                     "3 файла на ден безплатно."),
            "h1": "Субтитри от видео: готов SRT или VTT файл",
            "lead": ("Качи видео и EditorTools ще разпознае речта, ще я раздели на кратки реплики "
                     "с начален и краен час и ще ти даде SRT или VTT файл. Качваш го в YouTube или го "
                     "слагаш в програмата за монтаж и субтитрите са на място."),
            "cta": "Направи субтитри",
            "steps": [
                "Качи видеото до 500 MB: MP4, MOV, WEBM, MKV и други.",
                "Избери езика, на който се говори във видеото.",
                "Натисни „Транскрибирай“, отвори раздела SRT или VTT и натисни „Изтегли“.",
            ],
            "uses_title": "Какво получаваш",
            "uses": [
                "SRT или VTT файл с номерирани реплики и точни времена",
                "Текст без времена, ако ти трябва само стенограма",
                "Репликите следват естествените паузи в речта",
                "VTT е удобен за уеб плейъри и сайтове, SRT за програмите за монтаж",
                "Ако искаш субтитрите в самата картина, инструментът прави и MP4 с вградени субтитри",
            ],
            "faq": [
                ("Безплатно ли е?", "FREE"),
                ("Как да кача SRT файла в YouTube?",
                 "В YouTube Studio отвори видеото, влез в „Субтитри“, добави език и избери качване "
                 "на файл с времена. Посочи SRT или VTT файла, който свали от EditorTools."),
                ("Мога ли да поправя текста на субтитрите?",
                 "Да. SRT и VTT файловете са обикновен текст. Отвори ги с Notepad или TextEdit и поправи "
                 "думите, без да пипаш редовете с часовете. Програмите за монтаж също позволяват "
                 "редакция на субтитри."),
                ("SRT или VTT: кой да избера?",
                 "SRT е най-разпространеният формат и го приемат YouTube, Premiere Pro, "
                 "DaVinci Resolve и VLC. VTT е форматът за видео в браузъра и уеб плейърите. "
                 "Текстът и времената са едни и същи, сменя се само записът на часа."),
                ("Мога ли да вградя субтитрите в самото видео?",
                 "Да. След транскрипцията на видео под текста се появява „Видео със субтитри“. "
                 "Избираш стил и сваляш MP4 със субтитрите в картината. Безплатно е 1 видео на ден."),
                ("Превежда ли субтитрите на друг език?",
                 "Да. След транскрипцията избери език в „Превод на субтитрите“: български, английски, "
                 "немски, френски, испански или португалски. Текстът се превежда с изкуствен интелект (Google Gemini), "
                 "а времената остават същите, така че SRT, VTT и видеото със субтитри стават на новия език. "
                 "3 превода на ден са безплатни. Прегледай превода, преди да го публикуваш."),
            ],
        },
        "tts": {
            "slug": "tekst-v-govor",
            "nav": "Озвучаване на текст",
            "anchor": "#free-tts-anchor",
            "title": "Озвучаване на текст на български онлайн, безплатно | EditorTools",
            "desc": ("Озвучи текст на български онлайн: постави текста, чуй го на глас и го свали като "
                     "WAV файл. 10 гласа с изкуствен интелект, без регистрация, 3 озвучавания на ден безплатно."),
            "h1": "Озвучаване на текст на български",
            "lead": ("Озвучи текст на български за секунди, онлайн и без програма. "
                     "Постави текст, избери глас и натисни „Прочети текста“. EditorTools озвучава "
                     "текста с изкуствен интелект (Google Gemini), пуска го в браузъра и можеш да "
                     "го свалиш като WAV файл. "
                     "Удобно е да чуеш сценарий, преди да го запишеш, да провериш как звучи текст "
                     "или да слушаш, вместо да четеш."),
            "cta": "Озвучи текст",
            "steps": [
                "Напиши или постави текста в полето „Свободен текст“.",
                "Избери един от 10-те гласа: 5 мъжки и 5 женски.",
                "Натисни „Прочети текста“, слушай и при нужда натисни „Изтегли аудио (WAV)“.",
            ],
            "uses_title": "За какво е удобно",
            "uses": [
                "Озвучаване на видео за YouTube, TikTok или Instagram: сваляш гласа като WAV и го слагаш в монтажа",
                "Глас за презентация, урок или реклама, свален като WAV файл",
                "Да чуеш сценарий или реклама, преди да ги запишеш",
                "Да провериш ритъма и дължината на текст",
                "Да слушаш статия или бележки, вместо да ги четеш",
                "Да чуеш на глас текст от транскрипция с бутона „Прочети всичко“",
            ],
            "faq": [
                ("Безплатно ли е?", "FREE"),
                ("Звучи ли естествено на български?",
                 "Гласовете са на Google Gemini и четат български с естествена интонация. "
                 "Понякога ударението в редки думи и имена не е вярно, затова чуй целия текст, "
                 "преди да разчиташ на него."),
                ("Как да озвуча текст на български?",
                 "Отвори инструмента, постави текста в полето „Свободен текст“, избери глас и натисни "
                 "„Прочети текста“. След това натисни „Изтегли аудио (WAV)“, ако искаш файла."),
                ("Трябва ли да инсталирам програма?",
                 "Не. Озвучаването става онлайн в браузъра, на компютър или телефон. "
                 "Има и приложение за Android в Google Play."),
                ("Колко гласа има?",
                 "10 гласа: 5 мъжки и 5 женски. Избираш ги от падащото меню до бутона."),
                ("Мога ли да сваля аудиото като файл?",
                 "Да. След като чуеш текста, натисни „Изтегли аудио (WAV)“. WAV файлът се "
                 "отваря във всяка програма за монтаж и на телефона."),
                ("Къде отива текстът ми?",
                 "Текстът се изпраща към Google Gemini, за да се генерира гласът. Пазим резултата "
                 "за кратко в паметта на сървъра, за да не го генерираме два пъти. Не искаме "
                 "регистрация и нямаш профил с текстове."),
            ],
        },
        "burn": {
            "slug": "video-sas-subtitri",
            "nav": "Видео със субтитри",
            "title": "Видео със субтитри: вгради субтитри във видео онлайн | EditorTools",
            "desc": ("Вгради субтитри във видео онлайн: качваш видеото, речта се разпознава и сваляш MP4 "
                     "със субтитрите в картината. Класически или едри за Reels и TikTok. "
                     "1 видео на ден безплатно."),
            "h1": "Видео със субтитри, вградени в картината",
            "lead": ("Качи видео и EditorTools ще разпознае речта, ще направи субтитрите и ще ги вгради "
                     "в самата картина. Сваляш готов MP4 файл и го качваш направо в Instagram, TikTok, "
                     "YouTube или Facebook, без програма за монтаж. Избираш класически субтитри долу или "
                     "едри надписи по няколко думи за Reels и TikTok."),
            "cta": "Направи видео със субтитри",
            "note": "note_burn",
            "steps": [
                "Качи видеото до 15 минути: MP4, MOV, WEBM, MKV и други.",
                "Избери езика, на който се говори, и натисни „Транскрибирай“.",
                "Под текста избери „Класически, долу“ или „Едри, за Reels и TikTok“ и натисни „Направи видео“.",
                "Когато е готово, натисни „Изтегли видеото (MP4)“.",
            ],
            "uses_title": "Какво получаваш",
            "uses": [
                "Класически стил: бели субтитри с черен контур долу, до два реда наведнъж",
                "Стил за Reels и TikTok: по няколко думи наведнъж, с главни букви, по-високо в кадъра",
                "Вертикалното видео остава вертикално, хоризонталното остава хоризонтално",
                "MP4 до 1080p със звука от оригинала",
                "Кирилицата се изписва правилно",
                "Много хора гледат клиповете без звук: със субтитри пак разбират какво казваш",
            ],
            "faq": [
                ("Безплатно ли е?", "FREE_BURN"),
                ("Колко дълго може да е видеото?",
                 "До 15 минути, а файлът до 500 MB. Видеата се обработват едно по едно, затова "
                 "понякога има кратко чакане на ред."),
                ("Става ли за Instagram Reels и TikTok?",
                 "Да. Избери „Едри, за Reels и TikTok“. Надписите са по няколко думи, с главни букви "
                 "и стоят по-високо в кадъра, над долната част с описанието и бутоните."),
                ("Мога ли да поправя дума, преди да вградя субтитрите?",
                 "Засега не в самия инструмент: субтитрите се вграждат така, както са разпознати. "
                 "Ако ти трябва пълен контрол, свали SRT файла, поправи го и добави субтитрите в "
                 "програмата за монтаж."),
                ("Мога ли да избера шрифт или цвят?",
                 "Не. Субтитрите са бели с черен контур, с шрифт, който се чете добре на всеки фон."),
                ("Колко време мога да сваля видеото?",
                 "Готовото видео е налично за сваляне 30 минути. След това се изтрива от сървъра. "
                 "Оригиналът се изтрива веднага след обработката."),
            ],
        },
    },
    # ------------------------------------------------------------------ EN
    "en": {
        "audio": {
            "slug": "audio-to-text",
            "nav": "Audio to text",
            "title": "Audio to Text Converter, Free Online Transcription | EditorTools",
            "desc": ("Convert audio or video to text online for free. Upload a file, AI transcribes it, "
                     "and you copy or download the text. English and 7 more languages, 3 files a day free."),
            "h1": "Convert audio to text, free online",
            "lead": ("Upload a recording of an interview, lecture, meeting or voice message and get the "
                     "text in minutes. EditorTools recognizes English, German, French, Spanish, Italian, "
                     "Portuguese, Russian and Bulgarian speech. Copy the finished transcript with one tap "
                     "or download it as a TXT file."),
            "cta": "Convert audio to text",
            "steps": [
                "Upload an audio or video file up to 500 MB: MP3, WAV, M4A, OGG, MP4, MOV and more.",
                "Choose the language of the recording or leave it on “Automatic”.",
                "Press “Transcribe”. The text appears line by line while the file is processed.",
            ],
            "uses_title": "What people use it for",
            "uses": [
                "Interviews and podcasts that need to become an article",
                "Lectures, webinars and training sessions",
                "Meetings, calls and minutes",
                "Voice notes and dictation",
                "Videos for YouTube and social media",
            ],
            "faq": [
                ("Is it free?", "FREE"),
                ("How accurate is the transcription?",
                 "Transcription runs on the Whisper speech recognition model. With a clear recording "
                 "and little noise, the text is very close to what was said. Loud background noise, "
                 "people talking over each other or strong accents cause mistakes, so read the text "
                 "before you use it. Larger models are more accurate but slower."),
                ("Which languages does it support?",
                 "English, German, French, Spanish, Italian, Portuguese, Russian and Bulgarian. "
                 "Pick the language of the recording or leave it on “Automatic”."),
                ("What files can I upload?",
                 "Audio and video files up to 500 MB: MP3, WAV, M4A, OGG, FLAC, MP4, MOV, WEBM and "
                 "other common formats. For video, only the sound is used."),
                ("Do you keep my recordings?",
                 "No. The file is processed on our server and deleted right after transcription. "
                 "No sign-up is needed."),
                ("Can I transcribe live from the microphone?",
                 "Yes. Press “Record from microphone”, speak, and the text appears right away. "
                 "This mode uses the browser’s own speech recognition and works best in Chrome."),
            ],
        },
        "subs": {
            "slug": "subtitles-from-video",
            "nav": "Subtitles from video",
            "title": "Generate Subtitles from Video, Free SRT and VTT Online | EditorTools",
            "desc": ("Generate subtitles from a video online. Upload the video, get the text with timings "
                     "and download a ready SRT or VTT file for YouTube, Premiere Pro or DaVinci Resolve. "
                     "3 files a day free."),
            "h1": "Generate subtitles from video: SRT or VTT file",
            "lead": ("Upload a video and EditorTools recognizes the speech, splits it into short lines with "
                     "start and end times and gives you an SRT or VTT file. Upload it to YouTube or drop it "
                     "into your editing app and the subtitles are in place."),
            "cta": "Generate subtitles",
            "steps": [
                "Upload the video up to 500 MB: MP4, MOV, WEBM, MKV and more.",
                "Choose the language spoken in the video.",
                "Press “Transcribe”, open the SRT or VTT tab and press “Download”.",
            ],
            "uses_title": "What you get",
            "uses": [
                "An SRT or VTT file with numbered lines and exact timings",
                "Plain text without timings if you only need a transcript",
                "Lines that follow the natural pauses in speech",
                "VTT for web players and websites, SRT for editing apps",
                "If you want the subtitles in the picture itself, the tool also makes an MP4 with burned-in subtitles",
            ],
            "faq": [
                ("Is it free?", "FREE"),
                ("How do I upload the SRT file to YouTube?",
                 "In YouTube Studio, open the video, go to “Subtitles”, add a language and choose to "
                 "upload a file with timing. Pick the SRT or VTT file you downloaded from EditorTools."),
                ("Can I fix the subtitle text?",
                 "Yes. SRT and VTT files are plain text. Open them in Notepad or TextEdit and correct the "
                 "words without touching the lines with times. Editing apps also let you edit subtitles."),
                ("SRT or VTT: which one should I choose?",
                 "SRT is the most common format and works in YouTube, Premiere Pro, DaVinci Resolve and "
                 "VLC. VTT is the format for video in the browser and web players. The text and timings "
                 "are the same, only the way the time is written differs."),
                ("Can I burn the subtitles into the video?",
                 "Yes. After you transcribe a video, “Video with subtitles” appears below the text. "
                 "Pick a style and download an MP4 with the subtitles in the picture. 1 video a day is free."),
                ("Does it translate the subtitles?",
                 "Yes. After the transcription, pick a language under “Translate subtitles”: Bulgarian, "
                 "English, German, French, Spanish or Portuguese. The text is translated with AI (Google Gemini) and the "
                 "timings stay the same, so the SRT, VTT and the video with subtitles switch to the new "
                 "language. 3 translations a day are free. Read the translation before you publish it."),
            ],
        },
        "tts": {
            "slug": "text-to-speech",
            "nav": "Text to speech",
            "anchor": "#free-tts-anchor",
            "title": "Text to Speech Online, Free with Natural AI Voices | EditorTools",
            "desc": ("Turn text into speech online: paste your text, hear it read aloud and download it as a "
                     "WAV file. 10 AI voices, no sign-up, 3 voiceovers a day free."),
            "h1": "Text to speech, free online",
            "lead": ("Turn text into natural speech in seconds, online and with nothing to install. Paste "
                     "your text, pick a voice and press “Read text”. EditorTools reads it with AI voices "
                     "from Google Gemini, plays it in the browser and lets you download it as a WAV file. "
                     "Handy for hearing a script before you record it, checking how a text sounds, or "
                     "listening instead of reading."),
            "cta": "Read my text aloud",
            "steps": [
                "Type or paste your text in the “Free text” box.",
                "Pick one of the 10 voices: 5 male and 5 female.",
                "Press “Read text”, listen, and press “Download audio (WAV)” if you want the file.",
            ],
            "uses_title": "What it is good for",
            "uses": [
                "Voiceover for YouTube, TikTok or Instagram videos: download the voice as WAV and add it in your editor",
                "A voice for a presentation, lesson or ad, saved as a WAV file",
                "Hearing a script or an ad before you record it",
                "Checking the rhythm and length of a text",
                "Listening to an article or notes instead of reading them",
                "Hearing a transcript read aloud with the “Read all” button",
            ],
            "faq": [
                ("Is it free?", "FREE"),
                ("Does it sound natural?",
                 "The voices come from Google Gemini and read with natural intonation. They read the text "
                 "in the language it is written in, including English, German, French and Spanish. Rare "
                 "words and names are sometimes stressed wrongly, so listen to the whole text before you "
                 "rely on it."),
                ("How do I turn text into speech?",
                 "Open the tool, paste your text in the “Free text” box, pick a voice and press “Read "
                 "text”. Then press “Download audio (WAV)” if you want the file."),
                ("Do I need to install anything?",
                 "No. It works online in the browser, on a computer or a phone. There is also an Android "
                 "app on Google Play."),
                ("How many voices are there?",
                 "10 voices: 5 male and 5 female. Pick one from the menu next to the button."),
                ("Can I download the audio as a file?",
                 "Yes. After you hear the text, press “Download audio (WAV)”. The WAV file opens in any "
                 "editing app and on your phone."),
                ("Where does my text go?",
                 "The text is sent to Google Gemini to generate the voice. We keep the result in the "
                 "server’s memory for a short time so we don’t generate it twice. No sign-up, and there "
                 "is no account storing your texts."),
            ],
        },
        "burn": {
            "slug": "add-subtitles-to-video",
            "nav": "Add subtitles to video",
            "title": "Add Subtitles to Video Online, Burned-in Captions for Reels and TikTok | EditorTools",
            "desc": ("Add subtitles to a video online: upload it, the speech is recognized and you download an "
                     "MP4 with the subtitles burned in. Classic or big captions for Reels and TikTok. "
                     "1 video a day free."),
            "h1": "Add subtitles to video, burned into the picture",
            "lead": ("Upload a video and EditorTools recognizes the speech, creates the subtitles and burns "
                     "them into the picture. You download a ready MP4 and post it straight to Instagram, "
                     "TikTok, YouTube or Facebook, with no editing app. Choose classic subtitles at the "
                     "bottom or big captions a few words at a time for Reels and TikTok."),
            "cta": "Add subtitles to my video",
            "note": "note_burn",
            "steps": [
                "Upload a video up to 15 minutes long: MP4, MOV, WEBM, MKV and more.",
                "Choose the spoken language and press “Transcribe”.",
                "Below the text, choose “Classic, at the bottom” or “Big, for Reels and TikTok” and press “Make video”.",
                "When it is ready, press “Download video (MP4)”.",
            ],
            "uses_title": "What you get",
            "uses": [
                "Classic style: white subtitles with a black outline at the bottom, up to two lines at a time",
                "Reels and TikTok style: a few words at a time, in capital letters, higher up in the frame",
                "Vertical video stays vertical, horizontal stays horizontal",
                "An MP4 up to 1080p with the original sound",
                "Captions in English, German, French, Spanish and more",
                "Many people watch clips with the sound off: with subtitles they still get what you say",
            ],
            "faq": [
                ("Is it free?", "FREE_BURN"),
                ("How long can the video be?",
                 "Up to 15 minutes, and the file up to 500 MB. Videos are processed one at a time, so "
                 "sometimes there is a short wait in line."),
                ("Does it work for Instagram Reels and TikTok?",
                 "Yes. Choose “Big, for Reels and TikTok”. The captions show a few words at a time, in "
                 "capital letters, and sit higher in the frame, above the area with the caption and buttons."),
                ("Can I fix a word before the subtitles are burned in?",
                 "Not in the tool yet: the subtitles are burned in as they were recognized. If you need "
                 "full control, download the SRT file, fix it and add the subtitles in your editing app."),
                ("Can I choose the font or color?",
                 "No. The subtitles are white with a black outline, in a font that reads well on any background."),
                ("How long can I download the video?",
                 "The finished video can be downloaded for 30 minutes. After that it is deleted from the "
                 "server. The original is deleted right after processing."),
            ],
        },
    },
    # ------------------------------------------------------------------ DE
    "de": {
        "audio": {
            "slug": "audio-in-text",
            "nav": "Audio in Text",
            "title": "Audio in Text umwandeln: Audio und Sprachdateien kostenlos online transkribieren | EditorTools",
            "desc": ("Audio, Sprachdatei oder Video online in Text umwandeln: Datei hochladen, die KI "
                     "transkribiert sie, du kopierst den Text oder lädst ihn herunter. Auch Sprachnachrichten "
                     "als OGG oder OPUS. 3 Dateien pro Tag kostenlos, ohne Anmeldung."),
            "h1": "Audio in Text umwandeln, kostenlos",
            "lead": ("Lade die Aufnahme eines Interviews, einer Vorlesung, eines Meetings oder einer "
                     "Sprachnachricht hoch und erhalte den Text in wenigen Minuten. So wandelst du jede Sprachdatei "
                     "in Text um, ohne selbst abzutippen. EditorTools erkennt "
                     "Deutsch, Englisch, Französisch, Spanisch, Italienisch, Portugiesisch, Russisch und "
                     "Bulgarisch. Den fertigen Text kopierst du mit einem Klick oder lädst ihn als TXT-Datei "
                     "herunter."),
            "cta": "Audio in Text umwandeln",
            "steps": [
                "Lade eine Audio- oder Videodatei bis 500 MB hoch: MP3, WAV, M4A, OGG, OPUS, MP4, MOV und mehr.",
                "Wähle die Sprache der Aufnahme oder lass „Automatisch“ stehen.",
                "Tippe auf „Transkribieren“. Der Text erscheint Zeile für Zeile, während die Datei verarbeitet wird.",
            ],
            "uses_title": "Wofür es genutzt wird",
            "uses": [
                "Interviews und Podcasts, aus denen ein Artikel werden soll",
                "Vorlesungen, Webinare und Schulungen",
                "Meetings, Telefonate und Protokolle",
                "Sprachnotizen und Diktate",
                "Videos für YouTube und Social Media",
            ],
            "faq": [
                ("Ist es kostenlos?", "FREE"),
                ("Wie genau ist die Transkription?",
                 "Die Transkription läuft mit dem Spracherkennungsmodell Whisper. Bei einer klaren "
                 "Aufnahme ohne viel Lärm ist der Text sehr nah am Gesagten. Bei lauten Hintergrund"
                 "geräuschen, wenn mehrere Leute gleichzeitig sprechen, oder bei starkem Dialekt gibt es "
                 "Fehler. Lies den Text deshalb durch, bevor du ihn verwendest. Größere Modelle sind "
                 "genauer, arbeiten aber langsamer."),
                ("Welche Sprachen werden unterstützt?",
                 "Deutsch, Englisch, Französisch, Spanisch, Italienisch, Portugiesisch, Russisch und "
                 "Bulgarisch. Wähle die Sprache der Aufnahme oder lass „Automatisch“ stehen."),
                ("Welche Dateien kann ich hochladen?",
                 "Audio- und Videodateien bis 500 MB: MP3, WAV, M4A, OGG, FLAC, MP4, MOV, WEBM und andere "
                 "gängige Formate. Bei Videos wird nur der Ton verwendet."),
                ("Kann ich Sprachnachrichten transkribieren?",
                 "Ja. Speichere oder teile die Sprachnachricht zuerst als Datei auf dein Handy oder deinen "
                 "Computer. Sprachnachrichten sind meist OGG-, OPUS- oder M4A-Dateien, und alle drei kannst "
                 "du hochladen. Danach tippst du auf „Transkribieren“ und bekommst den Text."),
                ("Speichert ihr meine Aufnahmen?",
                 "Nein. Die Datei wird auf unserem Server verarbeitet und direkt nach der Transkription "
                 "gelöscht. Eine Anmeldung ist nicht nötig."),
                ("Kann ich live über das Mikrofon transkribieren?",
                 "Ja. Tippe auf „Mit Mikrofon aufnehmen“, sprich, und der Text erscheint sofort. Dieser "
                 "Modus nutzt die Spracherkennung des Browsers und funktioniert am besten in Chrome."),
            ],
        },
        "subs": {
            "slug": "untertitel-erstellen",
            "nav": "Untertitel erstellen",
            "title": "Untertitel aus Video erstellen, SRT und VTT kostenlos online | EditorTools",
            "desc": ("Untertitel für ein Video automatisch erstellen: Video hochladen, Text mit Zeitangaben "
                     "erhalten und eine fertige SRT- oder VTT-Datei für YouTube, Premiere Pro oder "
                     "DaVinci Resolve herunterladen. 3 Dateien pro Tag kostenlos."),
            "h1": "Untertitel aus Video erstellen: SRT- oder VTT-Datei",
            "lead": ("Lade ein Video hoch: EditorTools erkennt die Sprache, teilt sie in kurze Zeilen mit "
                     "Start- und Endzeit und gibt dir eine SRT- oder VTT-Datei. Lade sie bei YouTube hoch "
                     "oder zieh sie in dein Schnittprogramm, und die Untertitel sitzen."),
            "cta": "Untertitel erstellen",
            "steps": [
                "Lade das Video bis 500 MB hoch: MP4, MOV, WEBM, MKV und mehr.",
                "Wähle die Sprache, die im Video gesprochen wird.",
                "Tippe auf „Transkribieren“, öffne den Reiter SRT oder VTT und tippe auf „Herunterladen“.",
            ],
            "uses_title": "Was du bekommst",
            "uses": [
                "Eine SRT- oder VTT-Datei mit nummerierten Zeilen und genauen Zeitangaben",
                "Reinen Text ohne Zeiten, wenn du nur ein Transkript brauchst",
                "Zeilen, die den natürlichen Sprechpausen folgen",
                "VTT für Web-Player und Websites, SRT für Schnittprogramme",
                "Wenn du die Untertitel direkt im Bild willst, erstellt das Tool auch ein MP4 mit eingebrannten Untertiteln",
            ],
            "faq": [
                ("Ist es kostenlos?", "FREE"),
                ("Wie lade ich die SRT-Datei bei YouTube hoch?",
                 "Öffne das Video in YouTube Studio, geh zu „Untertitel“, füge eine Sprache hinzu und "
                 "wähle das Hochladen einer Datei mit Zeitangaben. Wähle die SRT- oder VTT-Datei, die du "
                 "bei EditorTools heruntergeladen hast."),
                ("Kann ich den Text der Untertitel korrigieren?",
                 "Ja. SRT- und VTT-Dateien sind reiner Text. Öffne sie mit dem Editor oder TextEdit und "
                 "korrigiere die Wörter, ohne die Zeilen mit den Zeiten zu ändern. Auch Schnittprogramme "
                 "lassen dich Untertitel bearbeiten."),
                ("SRT oder VTT: Was soll ich nehmen?",
                 "SRT ist das verbreitetste Format und funktioniert in YouTube, Premiere Pro, DaVinci "
                 "Resolve und VLC. VTT ist das Format für Videos im Browser und in Web-Playern. Text und "
                 "Zeiten sind gleich, nur die Schreibweise der Zeit ist anders."),
                ("Kann ich die Untertitel ins Video einbrennen?",
                 "Ja. Nach der Transkription eines Videos erscheint unter dem Text „Video mit Untertiteln“. "
                 "Du wählst einen Stil und lädst ein MP4 mit den Untertiteln im Bild herunter. 1 Video pro "
                 "Tag ist kostenlos."),
                ("Werden die Untertitel übersetzt?",
                 "Ja. Wähle nach der Transkription unter „Untertitel übersetzen“ eine Sprache: Bulgarisch, "
                 "Englisch, Deutsch, Französisch, Spanisch oder Portugiesisch. Der Text wird mit KI (Google Gemini) übersetzt, "
                 "die Zeitangaben bleiben gleich, so sind SRT, VTT und das Video mit Untertiteln in der neuen "
                 "Sprache. 3 Übersetzungen pro Tag sind kostenlos. Lies die Übersetzung, bevor du sie "
                 "veröffentlichst."),
            ],
        },
        "tts": {
            "slug": "text-in-sprache",
            "nav": "Text in Sprache",
            "anchor": "#free-tts-anchor",
            "title": "Text in Sprache umwandeln, kostenlos online vorlesen lassen | EditorTools",
            "desc": ("Text online in Sprache umwandeln: Text einfügen, vorlesen lassen und als WAV-Datei "
                     "herunterladen. 10 KI-Stimmen, ohne Anmeldung, 3 Sprachausgaben pro Tag kostenlos."),
            "h1": "Text vorlesen lassen: Text in Sprache umwandeln, kostenlos",
            "lead": ("Lass dir Text in Sekunden mit natürlicher Stimme vorlesen, online und ohne Installation. "
                     "Füge den Text ein, wähle eine Stimme und tippe auf „Text vorlesen“. EditorTools liest "
                     "ihn mit KI-Stimmen von Google Gemini vor, spielt ihn im Browser ab und du kannst ihn als "
                     "WAV-Datei herunterladen. Praktisch, um ein Skript vor der Aufnahme zu hören, zu prüfen, "
                     "wie ein Text klingt, oder zuzuhören statt zu lesen."),
            "cta": "Text vorlesen lassen",
            "steps": [
                "Schreib oder füge den Text in das Feld „Freier Text“ ein.",
                "Wähle eine der 10 Stimmen: 5 männliche und 5 weibliche.",
                "Tippe auf „Text vorlesen“, hör zu und tippe bei Bedarf auf „Audio herunterladen (WAV)“.",
            ],
            "uses_title": "Wofür es praktisch ist",
            "uses": [
                "Voiceover für Videos auf YouTube, TikTok oder Instagram: Stimme als WAV laden und im Schnitt anlegen",
                "Eine Stimme für Präsentation, Lernvideo oder Werbung, als WAV-Datei",
                "Ein Skript oder einen Werbespot hören, bevor du ihn aufnimmst",
                "Rhythmus und Länge eines Textes prüfen",
                "Artikel oder Notizen anhören statt lesen",
                "Ein Transkript mit dem Button „Alles vorlesen“ anhören",
            ],
            "faq": [
                ("Ist es kostenlos?", "FREE"),
                ("Klingt es natürlich?",
                 "Die Stimmen kommen von Google Gemini und lesen mit natürlicher Betonung. Sie lesen den "
                 "Text in der Sprache, in der er geschrieben ist, also auch auf Deutsch. Seltene Wörter und "
                 "Namen werden manchmal falsch betont, hör dir den ganzen Text deshalb vorher an."),
                ("Wie lasse ich mir einen Text vorlesen?",
                 "Öffne das Tool, füge den Text in das Feld „Freier Text“ ein, wähle eine Stimme und tippe "
                 "auf „Text vorlesen“. Danach tippe auf „Audio herunterladen (WAV)“, wenn du die Datei willst."),
                ("Muss ich etwas installieren?",
                 "Nein. Es funktioniert online im Browser, am Computer oder am Handy. Es gibt auch eine "
                 "Android-App bei Google Play."),
                ("Wie viele Stimmen gibt es?",
                 "10 Stimmen: 5 männliche und 5 weibliche. Du wählst sie im Menü neben dem Button."),
                ("Kann ich das Audio als Datei herunterladen?",
                 "Ja. Nachdem du den Text gehört hast, tippe auf „Audio herunterladen (WAV)“. Die WAV-Datei "
                 "öffnet sich in jedem Schnittprogramm und am Handy."),
                ("Wohin geht mein Text?",
                 "Der Text wird an Google Gemini geschickt, um die Stimme zu erzeugen. Wir behalten das "
                 "Ergebnis kurz im Speicher des Servers, damit wir es nicht zweimal erzeugen. Keine Anmeldung "
                 "und kein Konto, in dem deine Texte gespeichert werden."),
            ],
        },
        "burn": {
            "slug": "untertitel-ins-video",
            "nav": "Untertitel ins Video",
            "title": "Untertitel ins Video einfügen, online für Reels und TikTok | EditorTools",
            "desc": ("Untertitel online ins Video einbrennen: Video hochladen, die Sprache wird erkannt und du "
                     "lädst ein MP4 mit Untertiteln im Bild herunter. Klassisch oder groß für Reels und TikTok. "
                     "1 Video pro Tag kostenlos."),
            "h1": "Untertitel ins Video einfügen, fest im Bild",
            "lead": ("Lade ein Video hoch: EditorTools erkennt die Sprache, erstellt die Untertitel und brennt "
                     "sie ins Bild ein. Du lädst ein fertiges MP4 herunter und postest es direkt auf Instagram, "
                     "TikTok, YouTube oder Facebook, ganz ohne Schnittprogramm. Wähle klassische Untertitel "
                     "unten oder große Captions mit wenigen Wörtern für Reels und TikTok."),
            "cta": "Untertitel ins Video einfügen",
            "note": "note_burn",
            "steps": [
                "Lade ein Video bis 15 Minuten hoch: MP4, MOV, WEBM, MKV und mehr.",
                "Wähle die gesprochene Sprache und tippe auf „Transkribieren“.",
                "Wähle unter dem Text „Klassisch, unten“ oder „Groß, für Reels und TikTok“ und tippe auf „Video erstellen“.",
                "Wenn es fertig ist, tippe auf „Video herunterladen (MP4)“.",
            ],
            "uses_title": "Was du bekommst",
            "uses": [
                "Klassischer Stil: weiße Untertitel mit schwarzem Rand unten, höchstens zwei Zeilen",
                "Stil für Reels und TikTok: wenige Wörter auf einmal, in Großbuchstaben, weiter oben im Bild",
                "Hochformat bleibt Hochformat, Querformat bleibt Querformat",
                "Ein MP4 bis 1080p mit dem Originalton",
                "Untertitel auf Deutsch, Englisch, Französisch, Spanisch und in weiteren Sprachen",
                "Viele schauen Clips ohne Ton: mit Untertiteln verstehen sie trotzdem, was du sagst",
            ],
            "faq": [
                ("Ist es kostenlos?", "FREE_BURN"),
                ("Wie lang darf das Video sein?",
                 "Bis 15 Minuten, die Datei bis 500 MB. Videos werden nacheinander verarbeitet, deshalb "
                 "kann es kurz eine Warteschlange geben."),
                ("Funktioniert es für Instagram Reels und TikTok?",
                 "Ja. Wähle „Groß, für Reels und TikTok“. Die Captions zeigen wenige Wörter auf einmal, in "
                 "Großbuchstaben, und stehen weiter oben im Bild, über dem Bereich mit Beschreibung und Buttons."),
                ("Kann ich ein Wort korrigieren, bevor die Untertitel eingebrannt werden?",
                 "Im Tool noch nicht: Die Untertitel werden so eingebrannt, wie sie erkannt wurden. Wenn du "
                 "volle Kontrolle brauchst, lade die SRT-Datei herunter, korrigiere sie und füge die "
                 "Untertitel im Schnittprogramm hinzu."),
                ("Kann ich Schrift oder Farbe wählen?",
                 "Nein. Die Untertitel sind weiß mit schwarzem Rand, in einer Schrift, die auf jedem "
                 "Hintergrund gut lesbar ist."),
                ("Wie lange kann ich das Video herunterladen?",
                 "Das fertige Video steht 30 Minuten zum Download bereit. Danach wird es vom Server gelöscht. "
                 "Das Original wird direkt nach der Verarbeitung gelöscht."),
            ],
        },
    },
    # ------------------------------------------------------------------ FR
    "fr": {
        "audio": {
            "slug": "transcription-audio-texte",
            "nav": "Audio en texte",
            "title": "Transcription audio en texte gratuite en ligne | EditorTools",
            "desc": ("Transforme un fichier audio ou vidéo en texte en ligne, gratuitement. Tu importes le "
                     "fichier, l’IA le transcrit, tu copies ou télécharges le texte. Français et 7 autres "
                     "langues, 3 fichiers par jour gratuits."),
            "h1": "Transcription audio en texte, gratuite",
            "lead": ("Importe l’enregistrement d’une interview, d’un cours, d’une réunion ou d’un message vocal "
                     "et récupère le texte en quelques minutes. EditorTools reconnaît le français, l’anglais, "
                     "l’allemand, l’espagnol, l’italien, le portugais, le russe et le bulgare. Tu copies le "
                     "texte d’un clic ou tu le télécharges en fichier TXT."),
            "cta": "Transcrire un audio en texte",
            "steps": [
                "Importe un fichier audio ou vidéo jusqu’à 500 Mo : MP3, WAV, M4A, OGG, MP4, MOV, etc.",
                "Choisis la langue de l’enregistrement ou laisse « Automatique ».",
                "Appuie sur « Transcrire ». Le texte apparaît ligne par ligne pendant le traitement du fichier.",
            ],
            "uses_title": "À quoi ça sert",
            "uses": [
                "Interviews et podcasts à transformer en article",
                "Cours, webinaires et formations",
                "Réunions, appels et comptes rendus",
                "Notes vocales et dictées",
                "Vidéos pour YouTube et les réseaux sociaux",
            ],
            "faq": [
                ("Est-ce gratuit ?", "FREE"),
                ("La transcription est-elle précise ?",
                 "La transcription utilise le modèle de reconnaissance vocale Whisper. Avec un enregistrement "
                 "clair et peu de bruit, le texte est très proche de ce qui a été dit. Un fond sonore fort, "
                 "des personnes qui parlent en même temps ou un accent marqué entraînent des erreurs : relis "
                 "le texte avant de l’utiliser. Les grands modèles sont plus précis mais plus lents."),
                ("Quelles langues sont prises en charge ?",
                 "Le français, l’anglais, l’allemand, l’espagnol, l’italien, le portugais, le russe et le "
                 "bulgare. Choisis la langue de l’enregistrement ou laisse « Automatique »."),
                ("Quels fichiers puis-je importer ?",
                 "Des fichiers audio et vidéo jusqu’à 500 Mo : MP3, WAV, M4A, OGG, FLAC, MP4, MOV, WEBM et "
                 "d’autres formats courants. Pour une vidéo, seul le son est utilisé."),
                ("Gardez-vous mes enregistrements ?",
                 "Non. Le fichier est traité sur notre serveur et supprimé juste après la transcription. "
                 "Aucune inscription n’est nécessaire."),
                ("Puis-je transcrire en direct depuis le micro ?",
                 "Oui. Appuie sur « Enregistrer au micro », parle, et le texte s’affiche aussitôt. Ce mode "
                 "utilise la reconnaissance vocale du navigateur et fonctionne mieux dans Chrome."),
            ],
        },
        "subs": {
            "slug": "sous-titres-video",
            "nav": "Sous-titres vidéo",
            "title": "Générer des sous-titres pour une vidéo, SRT et VTT gratuits | EditorTools",
            "desc": ("Génère automatiquement les sous-titres d’une vidéo en ligne. Importe la vidéo, récupère "
                     "le texte minuté et télécharge un fichier SRT ou VTT prêt pour YouTube, Premiere Pro ou "
                     "DaVinci Resolve. 3 fichiers par jour gratuits."),
            "h1": "Générer des sous-titres pour une vidéo : fichier SRT ou VTT",
            "lead": ("Importe une vidéo : EditorTools reconnaît la parole, la découpe en courtes répliques avec "
                     "heure de début et de fin et te donne un fichier SRT ou VTT. Tu l’envoies sur YouTube ou tu "
                     "le glisses dans ton logiciel de montage, et les sous-titres sont en place."),
            "cta": "Générer les sous-titres",
            "steps": [
                "Importe la vidéo jusqu’à 500 Mo : MP4, MOV, WEBM, MKV, etc.",
                "Choisis la langue parlée dans la vidéo.",
                "Appuie sur « Transcrire », ouvre l’onglet SRT ou VTT et appuie sur « Télécharger ».",
            ],
            "uses_title": "Ce que tu obtiens",
            "uses": [
                "Un fichier SRT ou VTT avec des répliques numérotées et des temps précis",
                "Le texte seul, sans temps, si tu as juste besoin d’une transcription",
                "Des répliques qui suivent les pauses naturelles de la parole",
                "VTT pour les lecteurs web et les sites, SRT pour les logiciels de montage",
                "Si tu veux les sous-titres dans l’image, l’outil crée aussi un MP4 avec sous-titres incrustés",
            ],
            "faq": [
                ("Est-ce gratuit ?", "FREE"),
                ("Comment importer le fichier SRT sur YouTube ?",
                 "Dans YouTube Studio, ouvre la vidéo, va dans « Sous-titres », ajoute une langue et choisis "
                 "d’importer un fichier avec synchronisation. Sélectionne le fichier SRT ou VTT téléchargé "
                 "sur EditorTools."),
                ("Puis-je corriger le texte des sous-titres ?",
                 "Oui. Les fichiers SRT et VTT sont du texte simple. Ouvre-les avec le Bloc-notes ou TextEdit "
                 "et corrige les mots sans toucher aux lignes avec les temps. Les logiciels de montage "
                 "permettent aussi de modifier les sous-titres."),
                ("SRT ou VTT : lequel choisir ?",
                 "SRT est le format le plus répandu : YouTube, Premiere Pro, DaVinci Resolve et VLC "
                 "l’acceptent. VTT est le format des vidéos dans le navigateur et des lecteurs web. Le texte "
                 "et les temps sont les mêmes, seule l’écriture de l’heure change."),
                ("Puis-je incruster les sous-titres dans la vidéo ?",
                 "Oui. Après la transcription d’une vidéo, « Vidéo avec sous-titres » apparaît sous le texte. "
                 "Tu choisis un style et tu télécharges un MP4 avec les sous-titres dans l’image. 1 vidéo par "
                 "jour est gratuite."),
                ("Les sous-titres sont-ils traduits ?",
                 "Oui. Après la transcription, choisis une langue dans « Traduire les sous-titres » : bulgare, "
                 "anglais, allemand, français, espagnol ou portugais. Le texte est traduit par l’IA (Google Gemini) et les "
                 "temps restent les mêmes, donc le SRT, le VTT et la vidéo sous-titrée passent dans la nouvelle "
                 "langue. 3 traductions par jour sont gratuites. Relis la traduction avant de la publier."),
            ],
        },
        "tts": {
            "slug": "synthese-vocale",
            "nav": "Synthèse vocale",
            "anchor": "#free-tts-anchor",
            "title": "Synthèse vocale gratuite en ligne, texte en voix naturelle | EditorTools",
            "desc": ("Synthèse vocale en ligne : colle ton texte, écoute-le à voix haute et télécharge-le en "
                     "fichier WAV. 10 voix IA, sans inscription, 3 lectures par jour gratuites."),
            "h1": "Synthèse vocale gratuite en ligne : ton texte lu à voix haute",
            "lead": ("Transforme un texte en voix naturelle en quelques secondes, en ligne et sans rien "
                     "installer. Colle ton texte, choisis une voix et appuie sur « Lire le texte ». EditorTools "
                     "le lit avec des voix IA de Google Gemini, le joue dans le navigateur et te permet de le "
                     "télécharger en fichier WAV. Pratique pour écouter un script avant de l’enregistrer, "
                     "vérifier comment sonne un texte ou écouter au lieu de lire."),
            "cta": "Écouter mon texte",
            "steps": [
                "Écris ou colle ton texte dans le champ « Texte libre ».",
                "Choisis l’une des 10 voix : 5 masculines et 5 féminines.",
                "Appuie sur « Lire le texte », écoute, puis sur « Télécharger l’audio (WAV) » si tu veux le fichier.",
            ],
            "uses_title": "Pour quoi c’est pratique",
            "uses": [
                "Voix off pour des vidéos YouTube, TikTok ou Instagram : télécharge la voix en WAV et ajoute-la au montage",
                "Une voix pour une présentation, un cours ou une pub, en fichier WAV",
                "Écouter un script ou une pub avant de l’enregistrer",
                "Vérifier le rythme et la longueur d’un texte",
                "Écouter un article ou des notes au lieu de les lire",
                "Écouter une transcription avec le bouton « Tout lire »",
            ],
            "faq": [
                ("Est-ce gratuit ?", "FREE"),
                ("Est-ce que la voix sonne naturelle ?",
                 "Les voix viennent de Google Gemini et lisent avec une intonation naturelle. Elles lisent "
                 "le texte dans la langue où il est écrit, le français compris. Les mots rares et les noms "
                 "sont parfois mal accentués : écoute tout le texte avant de t’y fier."),
                ("Comment faire lire un texte à voix haute ?",
                 "Ouvre l’outil, colle ton texte dans le champ « Texte libre », choisis une voix et appuie sur "
                 "« Lire le texte ». Ensuite, appuie sur « Télécharger l’audio (WAV) » si tu veux le fichier."),
                ("Faut-il installer un logiciel ?",
                 "Non. Tout se passe en ligne dans le navigateur, sur ordinateur ou sur téléphone. Il existe "
                 "aussi une application Android sur Google Play."),
                ("Combien de voix y a-t-il ?",
                 "10 voix : 5 masculines et 5 féminines. Tu les choisis dans le menu à côté du bouton."),
                ("Puis-je télécharger l’audio ?",
                 "Oui. Après avoir écouté le texte, appuie sur « Télécharger l’audio (WAV) ». Le fichier WAV "
                 "s’ouvre dans tous les logiciels de montage et sur le téléphone."),
                ("Où va mon texte ?",
                 "Le texte est envoyé à Google Gemini pour générer la voix. Nous gardons le résultat peu de "
                 "temps dans la mémoire du serveur pour ne pas le générer deux fois. Pas d’inscription, et "
                 "aucun compte ne stocke tes textes."),
            ],
        },
        "burn": {
            "slug": "incruster-sous-titres",
            "nav": "Incruster des sous-titres",
            "title": "Incruster des sous-titres dans une vidéo en ligne, pour Reels et TikTok | EditorTools",
            "desc": ("Incruste des sous-titres dans une vidéo en ligne : importe-la, la parole est reconnue et "
                     "tu télécharges un MP4 avec les sous-titres dans l’image. Classiques ou grands pour Reels "
                     "et TikTok. 1 vidéo par jour gratuite."),
            "h1": "Incruster des sous-titres dans une vidéo",
            "lead": ("Importe une vidéo : EditorTools reconnaît la parole, crée les sous-titres et les incruste "
                     "dans l’image. Tu télécharges un MP4 prêt à publier sur Instagram, TikTok, YouTube ou "
                     "Facebook, sans logiciel de montage. Choisis des sous-titres classiques en bas ou de "
                     "grands mots, quelques-uns à la fois, pour Reels et TikTok."),
            "cta": "Incruster les sous-titres",
            "note": "note_burn",
            "steps": [
                "Importe une vidéo de 15 minutes maximum : MP4, MOV, WEBM, MKV, etc.",
                "Choisis la langue parlée et appuie sur « Transcrire ».",
                "Sous le texte, choisis « Classique, en bas » ou « Grands, pour Reels et TikTok » et appuie sur « Créer la vidéo ».",
                "Quand c’est prêt, appuie sur « Télécharger la vidéo (MP4) ».",
            ],
            "uses_title": "Ce que tu obtiens",
            "uses": [
                "Style classique : sous-titres blancs avec contour noir en bas, deux lignes au maximum",
                "Style Reels et TikTok : quelques mots à la fois, en majuscules, plus haut dans l’image",
                "Une vidéo verticale reste verticale, une horizontale reste horizontale",
                "Un MP4 jusqu’à 1080p avec le son d’origine",
                "Sous-titres en français, anglais, allemand, espagnol et d’autres langues",
                "Beaucoup regardent les vidéos sans le son : avec des sous-titres, ils comprennent quand même",
            ],
            "faq": [
                ("Est-ce gratuit ?", "FREE_BURN"),
                ("Quelle durée maximale pour la vidéo ?",
                 "15 minutes, et 500 Mo pour le fichier. Les vidéos sont traitées une par une, il peut donc "
                 "y avoir une courte attente."),
                ("Est-ce adapté aux Reels Instagram et à TikTok ?",
                 "Oui. Choisis « Grands, pour Reels et TikTok ». Les sous-titres affichent quelques mots à la "
                 "fois, en majuscules, et se placent plus haut dans l’image, au-dessus de la zone de la "
                 "description et des boutons."),
                ("Puis-je corriger un mot avant l’incrustation ?",
                 "Pas encore dans l’outil : les sous-titres sont incrustés tels qu’ils ont été reconnus. Si tu "
                 "veux tout contrôler, télécharge le fichier SRT, corrige-le et ajoute les sous-titres dans "
                 "ton logiciel de montage."),
                ("Puis-je choisir la police ou la couleur ?",
                 "Non. Les sous-titres sont blancs avec un contour noir, dans une police lisible sur tous "
                 "les fonds."),
                ("Combien de temps puis-je télécharger la vidéo ?",
                 "La vidéo terminée reste disponible 30 minutes. Elle est ensuite supprimée du serveur. "
                 "L’original est supprimé juste après le traitement."),
            ],
        },
    },
    # ------------------------------------------------------------------ ES
    "es": {
        "audio": {
            "slug": "audio-a-texto",
            "nav": "Audio a texto",
            "title": "Convertir audio a texto gratis online | EditorTools",
            "desc": ("Convierte audio o vídeo a texto online y gratis. Subes el archivo, la IA lo transcribe y "
                     "copias o descargas el texto. Español y 7 idiomas más, 3 archivos al día gratis."),
            "h1": "Convertir audio a texto gratis",
            "lead": ("Sube la grabación de una entrevista, una clase, una reunión o un mensaje de voz y recibe "
                     "el texto en minutos. EditorTools reconoce español, inglés, alemán, francés, italiano, "
                     "portugués, ruso y búlgaro. Copias el texto con un toque o lo descargas como archivo TXT."),
            "cta": "Convertir audio a texto",
            "steps": [
                "Sube un archivo de audio o vídeo de hasta 500 MB: MP3, WAV, M4A, OGG, MP4, MOV y más.",
                "Elige el idioma de la grabación o deja «Automático».",
                "Pulsa «Transcribir». El texto aparece línea a línea mientras se procesa el archivo.",
            ],
            "uses_title": "Para qué se usa",
            "uses": [
                "Entrevistas y pódcasts que tienen que convertirse en un artículo",
                "Clases, webinars y formaciones",
                "Reuniones, llamadas y actas",
                "Notas de voz y dictados",
                "Vídeos para YouTube y redes sociales",
            ],
            "faq": [
                ("¿Es gratis?", "FREE"),
                ("¿Qué precisión tiene la transcripción?",
                 "La transcripción funciona con el modelo de reconocimiento de voz Whisper. Con una grabación "
                 "clara y poco ruido, el texto es muy fiel a lo que se dijo. Con mucho ruido de fondo, varias "
                 "personas hablando a la vez o un acento fuerte habrá errores, así que revisa el texto antes "
                 "de usarlo. Los modelos grandes son más precisos pero más lentos."),
                ("¿Qué idiomas admite?",
                 "Español, inglés, alemán, francés, italiano, portugués, ruso y búlgaro. Elige el idioma de "
                 "la grabación o deja «Automático»."),
                ("¿Qué archivos puedo subir?",
                 "Archivos de audio y vídeo de hasta 500 MB: MP3, WAV, M4A, OGG, FLAC, MP4, MOV, WEBM y otros "
                 "formatos habituales. Del vídeo solo se usa el sonido."),
                ("¿Guardáis mis grabaciones?",
                 "No. El archivo se procesa en nuestro servidor y se borra justo después de la transcripción. "
                 "No hace falta registrarse."),
                ("¿Puedo transcribir en directo desde el micrófono?",
                 "Sí. Pulsa «Grabar con micrófono», habla y el texto aparece al momento. Este modo usa el "
                 "reconocimiento de voz del navegador y funciona mejor en Chrome."),
            ],
        },
        "subs": {
            "slug": "subtitulos-de-video",
            "nav": "Subtítulos de vídeo",
            "title": "Generar subtítulos de un vídeo, SRT y VTT gratis online | EditorTools",
            "desc": ("Genera subtítulos automáticos de un vídeo online. Sube el vídeo, recibe el texto con "
                     "tiempos y descarga un archivo SRT o VTT listo para YouTube, Premiere Pro o DaVinci "
                     "Resolve. 3 archivos al día gratis."),
            "h1": "Generar subtítulos de un vídeo: archivo SRT o VTT",
            "lead": ("Sube un vídeo y EditorTools reconoce la voz, la divide en frases cortas con hora de inicio "
                     "y de fin y te da un archivo SRT o VTT. Lo subes a YouTube o lo arrastras a tu programa de "
                     "edición y los subtítulos quedan en su sitio."),
            "cta": "Generar subtítulos",
            "steps": [
                "Sube el vídeo de hasta 500 MB: MP4, MOV, WEBM, MKV y más.",
                "Elige el idioma que se habla en el vídeo.",
                "Pulsa «Transcribir», abre la pestaña SRT o VTT y pulsa «Descargar».",
            ],
            "uses_title": "Qué obtienes",
            "uses": [
                "Un archivo SRT o VTT con frases numeradas y tiempos exactos",
                "Texto sin tiempos si solo necesitas una transcripción",
                "Frases que siguen las pausas naturales del habla",
                "VTT para reproductores web y sitios, SRT para programas de edición",
                "Si quieres los subtítulos en la imagen, la herramienta también crea un MP4 con subtítulos incrustados",
            ],
            "faq": [
                ("¿Es gratis?", "FREE"),
                ("¿Cómo subo el archivo SRT a YouTube?",
                 "En YouTube Studio abre el vídeo, entra en «Subtítulos», añade un idioma y elige subir un "
                 "archivo con sincronización. Selecciona el archivo SRT o VTT que descargaste de EditorTools."),
                ("¿Puedo corregir el texto de los subtítulos?",
                 "Sí. Los archivos SRT y VTT son texto plano. Ábrelos con el Bloc de notas o TextEdit y corrige "
                 "las palabras sin tocar las líneas con los tiempos. Los programas de edición también permiten "
                 "editar subtítulos."),
                ("¿SRT o VTT: cuál elijo?",
                 "SRT es el formato más extendido y lo aceptan YouTube, Premiere Pro, DaVinci Resolve y VLC. "
                 "VTT es el formato para vídeo en el navegador y reproductores web. El texto y los tiempos son "
                 "los mismos, solo cambia cómo se escribe la hora."),
                ("¿Puedo incrustar los subtítulos en el vídeo?",
                 "Sí. Después de transcribir un vídeo, debajo del texto aparece «Vídeo con subtítulos». Eliges "
                 "un estilo y descargas un MP4 con los subtítulos en la imagen. 1 vídeo al día es gratis."),
                ("¿Traduce los subtítulos?",
                 "Sí. Después de la transcripción, elige un idioma en «Traducir subtítulos»: búlgaro, inglés, "
                 "alemán, francés, español o portugués. El texto se traduce con IA (Google Gemini) y los tiempos no cambian, "
                 "así que el SRT, el VTT y el vídeo con subtítulos pasan al nuevo idioma. 3 traducciones al día "
                 "son gratis. Revisa la traducción antes de publicarla."),
            ],
        },
        "tts": {
            "slug": "texto-a-voz",
            "nav": "Texto a voz",
            "anchor": "#free-tts-anchor",
            "title": "Texto a voz gratis: convertir texto en audio online | EditorTools",
            "desc": ("Texto a voz gratis: convierte texto en audio online. Pega el texto, escúchalo en voz alta "
                     "y descárgalo como archivo WAV. 10 voces de IA, sin registro, 3 locuciones al día gratis."),
            "h1": "Texto a voz gratis: convierte texto en audio",
            "lead": ("Convierte un texto en voz natural en segundos, online y sin instalar nada. Pega el texto, "
                     "elige una voz y pulsa «Leer el texto». EditorTools lo lee con voces de IA de Google "
                     "Gemini, lo reproduce en el navegador y puedes descargarlo como archivo WAV. Útil para "
                     "escuchar un guion antes de grabarlo, comprobar cómo suena un texto o escuchar en lugar "
                     "de leer."),
            "cta": "Convertir texto a voz",
            "steps": [
                "Escribe o pega el texto en el campo «Texto libre».",
                "Elige una de las 10 voces: 5 masculinas y 5 femeninas.",
                "Pulsa «Leer el texto», escucha y, si quieres el archivo, pulsa «Descargar audio (WAV)».",
            ],
            "uses_title": "Para qué es útil",
            "uses": [
                "Locución para vídeos de YouTube, TikTok o Instagram: descargas la voz en WAV y la añades en la edición",
                "Una voz para una presentación, una clase o un anuncio, en archivo WAV",
                "Escuchar un guion o un anuncio antes de grabarlo",
                "Comprobar el ritmo y la duración de un texto",
                "Escuchar un artículo o unas notas en lugar de leerlos",
                "Escuchar una transcripción con el botón «Leer todo»",
            ],
            "faq": [
                ("¿Es gratis?", "FREE"),
                ("¿Suena natural?",
                 "Las voces son de Google Gemini y leen con entonación natural. Leen el texto en el idioma en "
                 "que está escrito, también en español. A veces el acento de palabras raras y nombres no es "
                 "correcto, así que escucha todo el texto antes de usarlo."),
                ("¿Cómo convierto un texto a voz?",
                 "Abre la herramienta, pega el texto en el campo «Texto libre», elige una voz y pulsa «Leer el "
                 "texto». Después pulsa «Descargar audio (WAV)» si quieres el archivo."),
                ("¿Tengo que instalar algo?",
                 "No. Funciona online en el navegador, en el ordenador o en el móvil. También hay una app para "
                 "Android en Google Play."),
                ("¿Cuántas voces hay?",
                 "10 voces: 5 masculinas y 5 femeninas. Las eliges en el menú junto al botón."),
                ("¿Puedo descargar el audio?",
                 "Sí. Después de escuchar el texto, pulsa «Descargar audio (WAV)». El archivo WAV se abre en "
                 "cualquier programa de edición y en el móvil."),
                ("¿Adónde va mi texto?",
                 "El texto se envía a Google Gemini para generar la voz. Guardamos el resultado poco tiempo en "
                 "la memoria del servidor para no generarlo dos veces. Sin registro y sin una cuenta que guarde "
                 "tus textos."),
            ],
        },
        "burn": {
            "slug": "video-con-subtitulos",
            "nav": "Vídeo con subtítulos",
            "title": "Poner subtítulos a un vídeo online, para Reels y TikTok | EditorTools",
            "desc": ("Pon subtítulos a un vídeo online: lo subes, se reconoce la voz y descargas un MP4 con los "
                     "subtítulos incrustados. Clásicos o grandes para Reels y TikTok. 1 vídeo al día gratis."),
            "h1": "Poner subtítulos a un vídeo, incrustados en la imagen",
            "lead": ("Sube un vídeo y EditorTools reconoce la voz, crea los subtítulos y los incrusta en la "
                     "imagen. Descargas un MP4 listo y lo publicas directamente en Instagram, TikTok, YouTube "
                     "o Facebook, sin programa de edición. Elige subtítulos clásicos abajo o textos grandes de "
                     "pocas palabras para Reels y TikTok."),
            "cta": "Poner subtítulos a mi vídeo",
            "note": "note_burn",
            "steps": [
                "Sube un vídeo de hasta 15 minutos: MP4, MOV, WEBM, MKV y más.",
                "Elige el idioma hablado y pulsa «Transcribir».",
                "Debajo del texto elige «Clásicos, abajo» o «Grandes, para Reels y TikTok» y pulsa «Crear vídeo».",
                "Cuando esté listo, pulsa «Descargar vídeo (MP4)».",
            ],
            "uses_title": "Qué obtienes",
            "uses": [
                "Estilo clásico: subtítulos blancos con borde negro abajo, dos líneas como máximo",
                "Estilo Reels y TikTok: pocas palabras a la vez, en mayúsculas, más arriba en la imagen",
                "El vídeo vertical sigue vertical y el horizontal sigue horizontal",
                "Un MP4 de hasta 1080p con el sonido original",
                "Subtítulos en español, inglés, alemán, francés y otros idiomas",
                "Mucha gente ve los vídeos sin sonido: con subtítulos entiende igual lo que dices",
            ],
            "faq": [
                ("¿Es gratis?", "FREE_BURN"),
                ("¿Cuánto puede durar el vídeo?",
                 "Hasta 15 minutos, y el archivo hasta 500 MB. Los vídeos se procesan de uno en uno, así que a "
                 "veces hay una breve espera."),
                ("¿Sirve para Instagram Reels y TikTok?",
                 "Sí. Elige «Grandes, para Reels y TikTok». Los subtítulos muestran pocas palabras a la vez, en "
                 "mayúsculas, y van más arriba en la imagen, por encima de la zona de la descripción y los botones."),
                ("¿Puedo corregir una palabra antes de incrustar los subtítulos?",
                 "Todavía no en la herramienta: los subtítulos se incrustan tal como se reconocieron. Si "
                 "necesitas control total, descarga el archivo SRT, corrígelo y añade los subtítulos en tu "
                 "programa de edición."),
                ("¿Puedo elegir la fuente o el color?",
                 "No. Los subtítulos son blancos con borde negro, con una fuente que se lee bien sobre cualquier fondo."),
                ("¿Cuánto tiempo puedo descargar el vídeo?",
                 "El vídeo terminado se puede descargar durante 30 minutos. Después se borra del servidor. "
                 "El original se borra justo después del procesamiento."),
            ],
        },
    },
    # ------------------------------------------------------------------ PT (Brazil)
    "pt": {
        "audio": {
            "slug": "transcrever-audio-em-texto",
            "nav": "Áudio em texto",
            "title": "Transcrever áudio em texto grátis online | EditorTools",
            "desc": ("Transcreva áudio ou vídeo em texto online e grátis. Envie o arquivo, a IA transcreve e "
                     "você copia ou baixa o texto. Português e mais 7 idiomas, 3 arquivos por dia grátis."),
            "h1": "Transcrever áudio em texto grátis",
            "lead": ("Envie a gravação de uma entrevista, aula, reunião ou mensagem de voz e receba o texto em "
                     "minutos. O EditorTools reconhece português, inglês, espanhol, alemão, francês, italiano, "
                     "russo e búlgaro. Você copia o texto com um toque ou baixa como arquivo TXT."),
            "cta": "Transcrever áudio em texto",
            "steps": [
                "Envie um arquivo de áudio ou vídeo de até 500 MB: MP3, WAV, M4A, OGG, MP4, MOV e outros.",
                "Escolha o idioma da gravação ou deixe \"Automático\".",
                "Toque em \"Transcrever\". O texto aparece linha por linha enquanto o arquivo é processado.",
            ],
            "uses_title": "Para que serve",
            "uses": [
                "Entrevistas e podcasts que precisam virar artigo",
                "Aulas, webinars e treinamentos",
                "Reuniões, ligações e atas",
                "Áudios do WhatsApp, notas de voz e ditados",
                "Vídeos para YouTube e redes sociais",
            ],
            "faq": [
                ("É grátis?", "FREE"),
                ("A transcrição é precisa?",
                 "A transcrição usa o modelo de reconhecimento de fala Whisper. Com uma gravação clara e pouco "
                 "ruído, o texto fica bem fiel ao que foi dito. Com muito ruído de fundo, várias pessoas falando "
                 "ao mesmo tempo ou sotaque forte haverá erros, então revise o texto antes de usar. Os modelos "
                 "grandes são mais precisos, mas mais lentos."),
                ("Quais idiomas são aceitos?",
                 "Português, inglês, espanhol, alemão, francês, italiano, russo e búlgaro. Escolha o idioma da "
                 "gravação ou deixe \"Automático\"."),
                ("Quais arquivos posso enviar?",
                 "Arquivos de áudio e vídeo de até 500 MB: MP3, WAV, M4A, OGG, OPUS, FLAC, MP4, MOV, WEBM e outros "
                 "formatos comuns. Do vídeo só o som é usado."),
                ("Vocês guardam minhas gravações?",
                 "Não. O arquivo é processado no nosso servidor e apagado logo depois da transcrição. Não precisa "
                 "de cadastro."),
                ("Posso transcrever ao vivo pelo microfone?",
                 "Sim. Toque em \"Gravar com o microfone\", fale e o texto aparece na hora. Esse modo usa o "
                 "reconhecimento de voz do navegador e funciona melhor no Chrome."),
            ],
        },
        "subs": {
            "slug": "legendas-para-video",
            "nav": "Legendas para vídeo",
            "title": "Gerar legendas automáticas para vídeo, SRT e VTT grátis | EditorTools",
            "desc": ("Gere legendas automáticas de um vídeo online. Envie o vídeo, receba o texto com os tempos "
                     "e baixe um arquivo SRT ou VTT pronto para YouTube, Premiere Pro ou DaVinci Resolve. "
                     "3 arquivos por dia grátis."),
            "h1": "Legendas automáticas para vídeo: arquivo SRT ou VTT",
            "lead": ("Envie um vídeo e o EditorTools reconhece a fala, divide em frases curtas com hora de início "
                     "e de fim e entrega um arquivo SRT ou VTT. Você sobe no YouTube ou arrasta para o seu "
                     "programa de edição, e as legendas ficam no lugar certo."),
            "cta": "Gerar legendas",
            "steps": [
                "Envie o vídeo de até 500 MB: MP4, MOV, WEBM, MKV e outros.",
                "Escolha o idioma falado no vídeo.",
                "Toque em \"Transcrever\", abra a aba SRT ou VTT e toque em \"Baixar\".",
            ],
            "uses_title": "O que você recebe",
            "uses": [
                "Um arquivo SRT ou VTT com frases numeradas e tempos exatos",
                "Texto sem tempos, se você só precisa da transcrição",
                "Frases que seguem as pausas naturais da fala",
                "VTT para players e sites, SRT para programas de edição",
                "Se quiser as legendas na imagem, a ferramenta também cria um MP4 com as legendas gravadas",
            ],
            "faq": [
                ("É grátis?", "FREE"),
                ("Como envio o arquivo SRT para o YouTube?",
                 "No YouTube Studio, abra o vídeo, entre em \"Legendas\", adicione um idioma e escolha enviar um "
                 "arquivo com sincronização. Selecione o arquivo SRT ou VTT que você baixou do EditorTools."),
                ("Posso corrigir o texto das legendas?",
                 "Sim. Os arquivos SRT e VTT são texto simples. Abra no Bloco de Notas ou no TextEdit e corrija "
                 "as palavras sem mexer nas linhas com os tempos. Os programas de edição também deixam editar "
                 "legendas."),
                ("SRT ou VTT: qual escolher?",
                 "SRT é o formato mais comum e funciona no YouTube, Premiere Pro, DaVinci Resolve e VLC. VTT é o "
                 "formato para vídeo no navegador e players da web. O texto e os tempos são os mesmos, só muda "
                 "como a hora é escrita."),
                ("Posso gravar as legendas no vídeo?",
                 "Sim. Depois de transcrever um vídeo, aparece \"Vídeo com legendas\" embaixo do texto. Você "
                 "escolhe um estilo e baixa um MP4 com as legendas na imagem. 1 vídeo por dia é grátis."),
                ("Dá para traduzir as legendas?",
                 "Sim. Depois da transcrição, escolha um idioma em \"Traduzir legendas\": português, inglês, "
                 "espanhol, alemão, francês ou búlgaro. O texto é traduzido com IA (Google Gemini) e os tempos não "
                 "mudam, então o SRT, o VTT e o vídeo com legendas passam para o novo idioma. 3 traduções por dia "
                 "são grátis. Revise a tradução antes de publicar."),
            ],
        },
        "tts": {
            "slug": "texto-para-fala",
            "nav": "Texto para fala",
            "anchor": "#free-tts-anchor",
            "title": "Texto para fala grátis: converter texto em áudio online | EditorTools",
            "desc": ("Texto para fala grátis: converta texto em áudio online. Cole o texto, ouça em voz alta e "
                     "baixe como arquivo WAV. 10 vozes de IA, sem cadastro, 3 locuções por dia grátis."),
            "h1": "Texto para fala grátis: converta texto em áudio",
            "lead": ("Transforme um texto em voz natural em segundos, online e sem instalar nada. Cole o texto, "
                     "escolha uma voz e toque em \"Ler o texto\". O EditorTools lê com vozes de IA do Google "
                     "Gemini, toca no navegador e você pode baixar como arquivo WAV. Útil para ouvir um roteiro "
                     "antes de gravar, conferir como um texto soa ou ouvir em vez de ler."),
            "cta": "Converter texto em fala",
            "steps": [
                "Digite ou cole o texto no campo de texto livre.",
                "Escolha uma das 10 vozes: 5 masculinas e 5 femininas.",
                "Toque em \"Ler o texto\", ouça e, se quiser o arquivo, toque em \"Baixar áudio (WAV)\".",
            ],
            "uses_title": "Para que é útil",
            "uses": [
                "Narração para vídeos do YouTube, TikTok ou Instagram: baixe a voz em WAV e coloque na edição",
                "Uma voz para apresentação, aula ou anúncio, em arquivo WAV",
                "Ouvir um roteiro ou anúncio antes de gravar",
                "Conferir o ritmo e a duração de um texto",
                "Ouvir um artigo ou anotações em vez de ler",
                "Ouvir uma transcrição com o botão \"Ler tudo\"",
            ],
            "faq": [
                ("É grátis?", "FREE"),
                ("A voz soa natural?",
                 "As vozes são do Google Gemini e leem com entonação natural. Elas leem o texto no idioma em que "
                 "ele está escrito, também em português. Às vezes a pronúncia de palavras raras e nomes não sai "
                 "certa, então ouça o texto todo antes de usar."),
                ("Como converto um texto em fala?",
                 "Abra a ferramenta, cole o texto no campo de texto livre, escolha uma voz e toque em \"Ler o "
                 "texto\". Depois toque em \"Baixar áudio (WAV)\" se quiser o arquivo."),
                ("Preciso instalar alguma coisa?",
                 "Não. Funciona online no navegador, no computador ou no celular. Também existe um app para "
                 "Android no Google Play."),
                ("Quantas vozes existem?",
                 "10 vozes: 5 masculinas e 5 femininas. Você escolhe no menu ao lado do botão."),
                ("Posso baixar o áudio?",
                 "Sim. Depois de ouvir o texto, toque em \"Baixar áudio (WAV)\". O arquivo WAV abre em qualquer "
                 "programa de edição e no celular."),
                ("Para onde vai o meu texto?",
                 "O texto é enviado ao Google Gemini para gerar a voz. Guardamos o resultado por pouco tempo na "
                 "memória do servidor para não gerar duas vezes. Sem cadastro e sem conta que guarde seus textos."),
            ],
        },
        "burn": {
            "slug": "colocar-legenda-no-video",
            "nav": "Colocar legenda no vídeo",
            "title": "Colocar legenda no vídeo online, para Reels e TikTok | EditorTools",
            "desc": ("Coloque legenda no vídeo online: você envia, a fala é reconhecida e você baixa um MP4 com "
                     "as legendas gravadas na imagem. Clássicas ou grandes para Reels e TikTok. 1 vídeo por dia grátis."),
            "h1": "Colocar legenda no vídeo, gravada na imagem",
            "lead": ("Envie um vídeo e o EditorTools reconhece a fala, cria as legendas e grava na imagem. Você "
                     "baixa um MP4 pronto e publica direto no Instagram, TikTok, YouTube ou Facebook, sem programa "
                     "de edição. Escolha legendas clássicas embaixo ou textos grandes de poucas palavras para "
                     "Reels e TikTok."),
            "cta": "Colocar legenda no meu vídeo",
            "note": "note_burn",
            "steps": [
                "Envie um vídeo de até 15 minutos: MP4, MOV, WEBM, MKV e outros.",
                "Escolha o idioma falado e toque em \"Transcrever\".",
                "Embaixo do texto escolha \"Clássicas, embaixo\" ou \"Grandes, para Reels e TikTok\" e toque em \"Criar vídeo\".",
                "Quando ficar pronto, toque em \"Baixar vídeo (MP4)\".",
            ],
            "uses_title": "O que você recebe",
            "uses": [
                "Estilo clássico: legendas brancas com contorno preto embaixo, no máximo duas linhas",
                "Estilo Reels e TikTok: poucas palavras por vez, em maiúsculas, mais para cima na imagem",
                "O vídeo vertical continua vertical e o horizontal continua horizontal",
                "Um MP4 de até 1080p com o som original",
                "Legendas em português, inglês, espanhol e outros idiomas",
                "Muita gente assiste vídeos sem som: com legendas entende o que você diz",
            ],
            "faq": [
                ("É grátis?", "FREE_BURN"),
                ("Qual a duração máxima do vídeo?",
                 "Até 15 minutos, e o arquivo até 500 MB. Os vídeos são processados um de cada vez, então às "
                 "vezes há uma pequena espera."),
                ("Serve para Instagram Reels e TikTok?",
                 "Sim. Escolha \"Grandes, para Reels e TikTok\". As legendas mostram poucas palavras por vez, em "
                 "maiúsculas, e ficam mais para cima na imagem, acima da área da descrição e dos botões."),
                ("Posso corrigir uma palavra antes de gravar as legendas?",
                 "Ainda não na ferramenta: as legendas são gravadas como foram reconhecidas. Se precisar de "
                 "controle total, baixe o arquivo SRT, corrija e coloque as legendas no seu programa de edição."),
                ("Posso escolher a fonte ou a cor?",
                 "Não. As legendas são brancas com contorno preto, numa fonte fácil de ler em qualquer fundo."),
                ("Por quanto tempo posso baixar o vídeo?",
                 "O vídeo pronto pode ser baixado por 30 minutos. Depois é apagado do servidor. O original é "
                 "apagado logo depois do processamento."),
            ],
        },
    },
}

# Voice messages (WhatsApp, Telegram...) to text: the audio tool, a separate search intent.
WA = {
"bg": {
 "slug": "glasovo-saobshtenie-v-tekst", "nav": "Гласово съобщение в текст",
 "title": "Гласово съобщение от WhatsApp или Viber в текст, безплатно | EditorTools",
 "desc": ("Превърни гласово съобщение от WhatsApp, Viber или Telegram в текст. Запазваш аудиото, качваш го "
          "и прочиташ какво е казано. 3 файла на ден безплатно, без регистрация."),
 "h1": "Гласово съобщение в текст",
 "lead": ("Не можеш да слушаш дълго гласово съобщение в момента? Запази го от WhatsApp, Viber или Telegram, "
          "качи го тук и след секунди го прочиташ като текст. Работи с OPUS, OGG, M4A, MP3 и други формати."),
 "cta": "Превърни гласовото съобщение в текст",
 "steps": [
   "В чата задръж гласовото съобщение и избери „Сподели“ или „Запази“, за да имаш аудио файла на телефона.",
   "Отвори EditorTools, докосни полето за файл и избери аудиото.",
   "Натисни „Транскрибирай“ и копирай текста.",
 ],
 "uses_title": "Кога е полезно",
 "uses": [
   "На среща, в транспорта или навсякъде, където не можеш да пуснеш звук",
   "Дълги гласови съобщения, от които ти трябва само едно нещо",
   "Да запазиш важна информация (адрес, час, списък) като текст",
   "Да преведеш или препратиш казаното като съобщение",
 ],
 "faq": [
   ("Безплатно ли е?", "FREE"),
   ("Как да запазя гласовото съобщение от WhatsApp?",
    "На Android задръж съобщението, натисни „Сподели“ и го запази във файловете, или го намери в папка "
    "WhatsApp Voice Notes. На iPhone задръж, избери „Препрати“ или „Сподели“ и „Запази във Файлове“."),
   ("Кои езици разпознава?",
    "Български, английски, немски, френски, испански, италиански, португалски и руски. Избери езика или остави „Автоматично“."),
   ("Пазите ли съобщенията ми?",
    "Не. Файлът се обработва на нашия сървър и се изтрива веднага след транскрипцията. Не е нужна регистрация."),
   ("Колко точен е текстът?",
    "При ясен глас и малко шум текстът е много близо до казаното. При силен шум или лошо качество на записа "
    "може да има грешки, затова провери важните части."),
 ],
},
"en": {
 "slug": "voice-message-to-text", "nav": "Voice message to text",
 "title": "WhatsApp voice message to text, free online | EditorTools",
 "desc": ("Turn a WhatsApp, Telegram or Signal voice message into text. Save the audio, upload it and read what "
          "was said. 3 files a day for free, no sign-up."),
 "h1": "Voice message to text",
 "lead": ("Can't listen to a long voice message right now? Save it from WhatsApp, Telegram or Signal, upload it "
          "here and read it as text in seconds. Works with OPUS, OGG, M4A, MP3 and other formats."),
 "cta": "Turn a voice message into text",
 "steps": [
   "In the chat, long-press the voice message and choose Share or Save so the audio file is on your phone.",
   "Open EditorTools, tap the file area and pick the audio.",
   "Tap Transcribe and copy the text.",
 ],
 "uses_title": "When it helps",
 "uses": [
   "In a meeting, on the bus or anywhere you can't play sound",
   "Long voice messages when you only need one detail",
   "Keeping important details (an address, a time, a list) as text",
   "Translating or forwarding what was said as a written message",
 ],
 "faq": [
   ("Is it free?", "FREE"),
   ("How do I save a WhatsApp voice message?",
    "On Android, long-press the message, tap Share and save it to your files, or find it in the WhatsApp Voice "
    "Notes folder. On iPhone, long-press, choose Forward or Share, then Save to Files."),
   ("Which languages does it understand?",
    "English, Spanish, Portuguese, German, French, Italian, Russian and Bulgarian. Pick the language or leave it on Automatic."),
   ("Do you keep my messages?",
    "No. The file is processed on our server and deleted right after the transcription. No sign-up needed."),
   ("How accurate is the text?",
    "With a clear voice and little noise the text is very close to what was said. With loud noise or a poor "
    "recording there can be mistakes, so check the important parts."),
 ],
},
"de": {
 "slug": "sprachnachricht-in-text", "nav": "Sprachnachricht in Text",
 "title": "WhatsApp-Sprachnachricht in Text umwandeln, kostenlos | EditorTools",
 "desc": ("Wandle eine Sprachnachricht aus WhatsApp, Telegram oder Signal in Text um. Audio speichern, hochladen "
          "und lesen, was gesagt wurde. 3 Dateien pro Tag kostenlos, ohne Anmeldung."),
 "h1": "Sprachnachricht in Text umwandeln",
 "lead": ("Du kannst eine lange Sprachnachricht gerade nicht anhören? Speichere sie aus WhatsApp, Telegram oder "
          "Signal, lade sie hier hoch und lies sie in Sekunden als Text. Funktioniert mit OPUS, OGG, M4A, MP3 und mehr."),
 "cta": "Sprachnachricht in Text umwandeln",
 "steps": [
   "Im Chat die Sprachnachricht lange drücken und „Teilen“ oder „Speichern“ wählen, damit die Audiodatei auf dem Handy ist.",
   "EditorTools öffnen, auf das Dateifeld tippen und die Audiodatei auswählen.",
   "Auf „Transkribieren“ tippen und den Text kopieren.",
 ],
 "uses_title": "Wann es hilft",
 "uses": [
   "In einer Besprechung, im Bus oder überall, wo du keinen Ton abspielen kannst",
   "Lange Sprachnachrichten, aus denen du nur eine Info brauchst",
   "Wichtiges (Adresse, Uhrzeit, Liste) als Text behalten",
   "Das Gesagte übersetzen oder als Textnachricht weiterleiten",
 ],
 "faq": [
   ("Ist es kostenlos?", "FREE"),
   ("Wie speichere ich eine WhatsApp-Sprachnachricht?",
    "Auf Android die Nachricht lange drücken, „Teilen“ tippen und in den Dateien speichern, oder sie im Ordner "
    "„WhatsApp Voice Notes“ finden. Auf dem iPhone lange drücken, „Weiterleiten“ oder „Teilen“ und „In Dateien sichern“ wählen."),
   ("Welche Sprachen werden erkannt?",
    "Deutsch, Englisch, Französisch, Spanisch, Italienisch, Portugiesisch, Russisch und Bulgarisch. Wähle die Sprache oder lass „Automatisch“."),
   ("Speichert ihr meine Nachrichten?",
    "Nein. Die Datei wird auf unserem Server verarbeitet und direkt nach der Transkription gelöscht. Keine Anmeldung nötig."),
   ("Wie genau ist der Text?",
    "Bei klarer Stimme und wenig Lärm ist der Text sehr nah am Gesagten. Bei starkem Lärm oder schlechter Aufnahme "
    "kann es Fehler geben, prüfe also die wichtigen Stellen."),
 ],
},
"fr": {
 "slug": "message-vocal-en-texte", "nav": "Message vocal en texte",
 "title": "Message vocal WhatsApp en texte, gratuit en ligne | EditorTools",
 "desc": ("Transforme un message vocal WhatsApp, Telegram ou Signal en texte. Enregistre l’audio, importe-le et lis "
          "ce qui a été dit. 3 fichiers par jour gratuits, sans inscription."),
 "h1": "Message vocal en texte",
 "lead": ("Tu ne peux pas écouter un long message vocal maintenant ? Enregistre-le depuis WhatsApp, Telegram ou "
          "Signal, importe-le ici et lis-le en texte en quelques secondes. Fonctionne avec OPUS, OGG, M4A, MP3 et d’autres formats."),
 "cta": "Transformer un message vocal en texte",
 "steps": [
   "Dans la discussion, appuie longuement sur le message vocal et choisis Partager ou Enregistrer pour avoir le fichier audio sur ton téléphone.",
   "Ouvre EditorTools, touche la zone de fichier et sélectionne l’audio.",
   "Touche « Transcrire » et copie le texte.",
 ],
 "uses_title": "Quand c’est utile",
 "uses": [
   "En réunion, dans le bus ou partout où tu ne peux pas mettre le son",
   "Les longs messages vocaux dont tu n’as besoin que d’une info",
   "Garder une info importante (adresse, heure, liste) en texte",
   "Traduire ou transférer ce qui a été dit en message écrit",
 ],
 "faq": [
   ("C’est gratuit ?", "FREE"),
   ("Comment enregistrer un message vocal WhatsApp ?",
    "Sur Android, appuie longuement sur le message, touche Partager et enregistre-le dans tes fichiers, ou trouve-le "
    "dans le dossier WhatsApp Voice Notes. Sur iPhone, appuie longuement, choisis Transférer ou Partager, puis Enregistrer dans Fichiers."),
   ("Quelles langues sont reconnues ?",
    "Français, anglais, allemand, espagnol, italien, portugais, russe et bulgare. Choisis la langue ou laisse « Automatique »."),
   ("Gardez-vous mes messages ?",
    "Non. Le fichier est traité sur notre serveur et supprimé juste après la transcription. Pas besoin d’inscription."),
   ("Le texte est-il précis ?",
    "Avec une voix claire et peu de bruit, le texte est très proche de ce qui a été dit. Avec beaucoup de bruit ou "
    "un enregistrement de mauvaise qualité, il peut y avoir des erreurs, vérifie donc les passages importants."),
 ],
},
"es": {
 "slug": "audio-de-whatsapp-a-texto", "nav": "Audio de WhatsApp a texto",
 "title": "Pasar audio de WhatsApp a texto gratis online | EditorTools",
 "desc": ("Convierte un audio de WhatsApp, Telegram o Signal en texto. Guarda el audio, súbelo y lee lo que se dijo. "
          "3 archivos al día gratis, sin registro."),
 "h1": "Pasar audio de WhatsApp a texto",
 "lead": ("¿No puedes escuchar un audio largo ahora? Guárdalo desde WhatsApp, Telegram o Signal, súbelo aquí y léelo "
          "como texto en segundos. Funciona con OPUS, OGG, M4A, MP3 y otros formatos."),
 "cta": "Pasar el audio a texto",
 "steps": [
   "En el chat, mantén pulsado el audio y elige Compartir o Guardar para tener el archivo en el móvil.",
   "Abre EditorTools, toca la zona de archivo y selecciona el audio.",
   "Toca «Transcribir» y copia el texto.",
 ],
 "uses_title": "Cuándo sirve",
 "uses": [
   "En una reunión, en el transporte o donde no puedas poner sonido",
   "Audios largos de los que solo necesitas un dato",
   "Guardar información importante (una dirección, una hora, una lista) como texto",
   "Traducir o reenviar lo que se dijo como mensaje escrito",
 ],
 "faq": [
   ("¿Es gratis?", "FREE"),
   ("¿Cómo guardo un audio de WhatsApp?",
    "En Android, mantén pulsado el mensaje, toca Compartir y guárdalo en tus archivos, o búscalo en la carpeta "
    "WhatsApp Voice Notes. En iPhone, mantén pulsado, elige Reenviar o Compartir y luego Guardar en Archivos."),
   ("¿Qué idiomas reconoce?",
    "Español, inglés, portugués, alemán, francés, italiano, ruso y búlgaro. Elige el idioma o deja «Automático»."),
   ("¿Guardáis mis audios?",
    "No. El archivo se procesa en nuestro servidor y se borra justo después de la transcripción. No hace falta registrarse."),
   ("¿Qué precisión tiene?",
    "Con una voz clara y poco ruido, el texto es muy fiel a lo que se dijo. Con mucho ruido o una grabación de mala "
    "calidad puede haber errores, así que revisa las partes importantes."),
 ],
},
"pt": {
 "slug": "transcrever-audio-do-whatsapp", "nav": "Áudio do WhatsApp em texto",
 "title": "Transcrever áudio do WhatsApp em texto grátis | EditorTools",
 "desc": ("Transforme um áudio do WhatsApp, Telegram ou Signal em texto. Salve o áudio, envie e leia o que foi dito. "
          "3 arquivos por dia grátis, sem cadastro."),
 "h1": "Transcrever áudio do WhatsApp em texto",
 "lead": ("Não dá para ouvir um áudio longo agora? Salve do WhatsApp, Telegram ou Signal, envie aqui e leia como texto "
          "em segundos. Funciona com OPUS, OGG, M4A, MP3 e outros formatos."),
 "cta": "Transcrever o áudio",
 "steps": [
   "No chat, toque e segure o áudio e escolha Compartilhar ou Salvar para ter o arquivo no celular.",
   "Abra o EditorTools, toque na área de arquivo e selecione o áudio.",
   "Toque em \"Transcrever\" e copie o texto.",
 ],
 "uses_title": "Quando ajuda",
 "uses": [
   "Em reunião, no ônibus ou onde você não pode ligar o som",
   "Áudios longos dos quais você só precisa de uma informação",
   "Guardar algo importante (endereço, horário, lista) como texto",
   "Traduzir ou encaminhar o que foi dito como mensagem escrita",
 ],
 "faq": [
   ("É grátis?", "FREE"),
   ("Como salvo um áudio do WhatsApp?",
    "No Android, toque e segure a mensagem, toque em Compartilhar e salve nos seus arquivos, ou procure na pasta "
    "WhatsApp Voice Notes. No iPhone, toque e segure, escolha Encaminhar ou Compartilhar e depois Salvar em Arquivos."),
   ("Quais idiomas reconhece?",
    "Português, inglês, espanhol, alemão, francês, italiano, russo e búlgaro. Escolha o idioma ou deixe \"Automático\"."),
   ("Vocês guardam meus áudios?",
    "Não. O arquivo é processado no nosso servidor e apagado logo depois da transcrição. Não precisa de cadastro."),
   ("O texto é preciso?",
    "Com voz clara e pouco ruído, o texto fica bem fiel ao que foi dito. Com muito ruído ou gravação ruim pode haver "
    "erros, então confira as partes importantes."),
 ],
},
}

for _l, _p in WA.items():
    PAGES[_l]["voice"] = _p
